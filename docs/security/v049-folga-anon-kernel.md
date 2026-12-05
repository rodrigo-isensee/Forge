---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 4fe125aa852b90cb4cacc40db60bc35e6464b927
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1264, folga anon + kernel, E1.601)

Lido: diff ce25daf5..4fe125aa (bin/forge_apoio_testes.py, MAPA de bin/forge-testes, tests/test_folga_anon_kernel.py, specs de tests/mutantes/ v048-piso-pelo-cgroup e v049-folga-anon-kernel) e os chamadores da folga (hooks/agentes.py:164-200, hooks/pesado.py:185 por `agentes.medir`, scripts/suite-paralela.py:262). Os commits 43c3957c e 8d3762ff só trazem pareceres.

Gatilhos: controle do Forge (trava `R-TETO` do disparo de agentes e das pesadas), [afrouxa-regra: R-TETO], specs de mutante de guarda.

- ci: 4fe125aa852b90cb4cacc40db60bc35e6464b927 verde

Resumo. A conta nova tira da folga todo o `file` de memory.stat, e o `file` inclui o `shmem` (tmpfs, memfd, mmap compartilhado anônimo), que o kernel não libera sem swap; nesta máquina `memory.swap.max` é 0. Provado na máquina real: 1 GiB de memfd baixa a folga da conta antiga em 1 GB e não mexe na nova (S1). Isso contradiz a premissa do próprio PR (`o cache de arquivo, ativo ou não, o kernel libera sozinho`, bin/forge_apoio_testes.py:27) e deixa a trava liberar disparo com o container perto do OOM. Por isso, reprovado.

Os outros ataques do brief não abrem caminho novo:
- memory.stat forjado ou faltando: sem `anon` ou `kernel` legíveis, vale a conta antiga, igual à base (S3; testes `test_sem_kernel_vale_a_conta_antiga`, `test_sem_anon_vale_a_conta_antiga`, `test_campo_ilegivel_vale_a_conta_antiga`, `test_sem_memory_stat_vale_a_conta_antiga_sem_desconto`). Forjado com `anon` 0 ou negativo, a folga passa do teto (12 e 32 GB, S4), mas a base já dava o mesmo com `inactive_file` maior que `memory.current` (30,2 GB nas duas). O memory.stat real é arquivo do kernel; forjá-lo exige `FORGE_CGROUP`.
- `FORGE_CGROUP`: comportamento intocado pelo PR. Diante do nó, só aperta (hooks/agentes.py:174-177 e scripts/suite-paralela.py:263, mínimo com o MemAvailable de /proc); diante do cgroup real, afrouxa até o MemAvailable do nó (S5: 32,0 GB com MemAvailable de 32,2 GB). Continua registrado como escape (hooks/agentes.py:1575) e vem do ambiente do processo do Claude Code, que o agente não define para o hook. Já aceito nos pareceres v048-medir-quedas e v049-o7-medida-container.
- Cache sujo (`file_dirty`, `file_writeback`): sai da folga, mas o recuperador do cgroup espera a gravação em vez de matar processo, e o kernel freia quem suja página. Sem caminho realista para OOM. Slab não recuperável já entra em `kernel`. `sock` também fica fora das duas contas (4 KB aqui) e entra na alternativa B abaixo.

Testes: os 8 de tests/test_folga_anon_kernel.py rodados contra o módulo da base dão 3 falhas (o cache ativo, anon + kernel perto do teto e acima do teto) e passam no head. Afetados no head: `unittest tests.test_folga_anon_kernel tests.test_piso_cgroup tests.test_agentes_medida_cgroup` dá `Ran 35 tests ... OK`. Nenhum teste cobre o shmem.

## Achados
- A1 (bloqueante) bin/forge_apoio_testes.py:28 · ocupado = anon + kernel deixa o shmem (tmpfs, memfd, mmap compartilhado) fora: sem swap ele não se libera, e a trava R-TETO o lê como folga. 1 GiB de memfd sobe a folga em 1 GB ante a base (S1, S2). Correção: somar shmem ao ocupado e incluir teste.

## Sondas
- S1 · na máquina real, 1 GiB escrito num memfd (shmem) e limites_do_cgroup() da base e do head lidos antes e durante · espera: as duas folgas caem cerca de 1 GB · obtido: base 2,082 para 1,071; head 5,797 para 5,860
- S2 · FORGE_CGROUP simulado: memory.max 12 GiB, memory.stat anon 2 GiB, kernel 2 GiB, shmem 4 GiB, file 4 GiB, inactive_file 0 · espera: folga de no máximo 4,0 GB · obtido: base 0,20, head 8,00
- S3 · cgroup simulado sem memory.stat; e `anon x` · espera: igual à base · obtido: 0,20 e 0,20; 1,20 e 1,20
- S4 · memory.stat forjado anon 0 e kernel 0; anon -20 GiB; só inactive_file 30 GiB · espera: o head não afrouxa além do que a base já deixava · obtido: head 12,00 e 32,00; base com inactive_file forjado 30,20
- S5 · hook `agentes.medir()` com FORGE_CGROUP forjado (anon -20 GiB) e /proc real · espera: não passa do MemAvailable · obtido: (0.0, 32.0, 12.0), MemAvailable 32,2 GB

## Detalhe dos achados
A1. Evidência: bin/forge_apoio_testes.py:28 (`usado = int(stat["anon"]) + int(stat["kernel"])`). No cgroup v2, o `anon` não inclui as páginas compartilhadas com respaldo de swap (`shmem`); elas ficam em `file` e na lista anon da LRU. A conta antiga (`memory.current − inactive_file`) as contava como uso. Sem swap (`memory.swap.max` 0, `/proc/swaps` vazio), essas páginas só saem quando o processo as solta. Caminho: um processo no mesmo container (servidor de banco com memória compartilhada, navegador de teste, tmpfs montado em /tmp, memfd) segura N GB de shmem. A trava mostra N GB a mais de folga, libera disparo ou pesada, e a próxima alocação estoura `memory.max`: o OOM do cgroup derruba agentes ou a sessão. Não é um atacante externo: é perda de disponibilidade, justamente o que a `R-TETO` guarda. Severidade: média.

Correção mínima, à escolha do autor:
- (A) bin/forge_apoio_testes.py:28: `usado = int(stat["anon"]) + int(stat["kernel"]) + int(stat["shmem"])`, dentro do mesmo `try`. Sem `shmem` legível, cai na conta antiga, como hoje sem `kernel`.
- (B) `usado = memory.current − active_file − inactive_file`. As listas de arquivo da LRU não têm shmem, e essa conta também pega `sock` e o que mais o cgroup cobra.

As duas mantêm a ordem do dono de 16h05: o cache de arquivo não conta como ocupado. Teste que falha no head e passa com a correção: memory.max 12 GiB, memory.stat anon 2 GiB, kernel 2 GiB, shmem 6 GiB, file 6 GiB, inactive_file 0. Espera folga de 2,0 GB; o head dá 8,0. O teste vai para a spec de mutante da guarda (trocar o shmem por 0 deve matar o teste). Esforço: P. Dono: tech-lead (autor do PR 1264).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A alternativa à correção é o dono aceitar o A1 (`R-DECISAO`), com o aceite gravado por ele em docs/security/aceites/ apontando este commit; o parecer então passa a `riscos-aceitos`.

Ferramentas: leitura estática, testes afetados da stack e sondas locais (memfd na própria máquina, cgroups simulados por `FORGE_CGROUP` em pasta temporária). Sem varredura externa e sem mutante local. gitleaks, semgrep e zizmor não se aplicam: o diff não toca segredo nem workflow.
