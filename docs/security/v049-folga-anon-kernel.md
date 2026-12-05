---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 61bcad6e4366270c0097720343a6f96545453d98
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1264, folga anon + kernel, volta 1, E1.628)

Revalidação por delta (a rodada anterior, reprovada no 4fe125aa, fica no git em b57b302c). Lido: `forge-check parecer delta` de 4fe125aa..61bcad6e. No domínio só bin/forge_apoio_testes.py (limites_do_cgroup). Também li o teste e a spec de mutante da volta, porque o teste novo é o que deixa a catraca vermelha (A2).

Gatilhos: controle do Forge (trava `R-TETO` do disparo de agentes e das pesadas), [afrouxa-regra: R-TETO], specs de mutante de guarda.

- ci: 61bcad6e4366270c0097720343a6f96545453d98 vermelho (catraca e catraca (conferência), run 47571173802, com o rótulo já aplicado; os demais checks do CI 47566541930 verdes; bateria (espera parecer) pendente)

Resumo. O A1 fechou. A conta nova (ocupado = anon + shmem + kernel − slab_reclaimable, bin/forge_apoio_testes.py:28-32) põe o shmem na conta: 1 GiB de memfd na máquina real baixa a folga do head em 1,02 GB (S1), e o cenário S2 dá 4,00 GB no head e na base. A guarda contra campo forjado (negativo, ou slab maior que kernel, cai na conta antiga) se segura (S6). Com anon, shmem, kernel e slab todos em 0, a folga vai ao teto. É o mesmo caso S4 da rodada anterior: só se chega a ele com `FORGE_CGROUP` forjado, a base já deixava igual com inactive_file forjado, e já foi aceito. Tirar o slab recuperável segue a ordem do Controlador de 16h30. O kernel o devolve sob pressão do cgroup, como faz com o cache de arquivo, e a guarda `slab > kernel` impede que o desconto passe do kernel. Por isso não há achado aí (aqui são 3,26 GB, o que explica a folga real do head, 10,2 GB contra 4,6 da base).

O delta trouxe um defeito novo, que barra o merge: tests/test_folga_anon_kernel.py:125 ganhou `skipTest`, e a contagem de pulos em tests/ subiu de 41 para 42. Isso é violação `R-CONFORMIDADE`. O título declara só `[afrouxa-regra: R-TETO]`, e o rótulo libera só as regras declaradas no título (tests/catraca.py:156-157). A catraca da rodada que começou depois do rótulo (21:26:15) continua vermelha (S7). Portanto não é verdade que a catraca vermelha "só espera o rótulo".

Testes afetados no head, um por vez: tests.test_folga_anon_kernel (`Ran 15 tests ... OK`), tests.test_piso_cgroup (OK), tests.test_agentes_medida_cgroup (OK). Os mutantes M1-M7 da spec só têm prova no CI.

Achado anterior: A1 (bloqueante, bin/forge_apoio_testes.py:28, shmem fora do ocupado) fechado em bf02b72e; prova em S1 e S2 e no teste test_sonda_s2_shmem_nao_vira_folga.

## Achados
- A2 (bloqueante) tests/test_folga_anon_kernel.py:125 · skipTest novo sobe os pulos em tests/ de 41 para 42 (R-CONFORMIDADE); o título só declara R-TETO, o rótulo não libera e a catraca segue vermelha após ele (S7). Correção: tirar o `if ... skipTest` (o CI e o Forge rodam em Linux) ou trocá-lo por asserção.

## Sondas
- S1 · na máquina real, 1 GiB escrito num memfd e limites_do_cgroup() da base e do head lidos antes e durante · espera: as duas folgas caem cerca de 1 GB · obtido: base 4,596 para 3,579; head 10,239 para 9,216
- S2 · FORGE_CGROUP simulado: memory.max 12 GiB, anon 2 GiB, kernel 2 GiB, shmem 4 GiB, slab_reclaimable 0, memory.current 8 GiB · espera: folga de no máximo 4,0 GB · obtido: base 4,00, head 4,00
- S6 · simulado: kernel -20 GiB; shmem -4 GiB; slab_reclaimable 2 GiB com kernel 1 GiB · espera: conta antiga, igual à base · obtido: base 8,00/6,00/8,00 e head 8,00/6,00/8,00
- S7 · `gh run view 47571173802 --log-failed` (catraca do head 61bcad6e, iniciada 21:26:17, rótulo em 21:26:15) · espera: conferência verde com o rótulo · obtido: R-CONFORMIDADE skip subiram de 41 para 42, exit 1

## Detalhe dos achados
A2. Evidência: tests/test_folga_anon_kernel.py:124-125 (`if not Path("/proc/meminfo").exists(): self.skipTest(...)`, em test_sonda_s5_medir_nao_passa_do_memavailable) e a regra em tests/catraca.py:606-615 (regra_testes_enfraquecidos). Caminho: não é ataque. É controle de conformidade quebrado no head, e o merge fica barrado enquanto a catraca estiver vermelha. Para liberar pelo rótulo, seria preciso declarar R-CONFORMIDADE no título, e afrouxar regra é decisão do dono (`R-DECISAO`). Correção mínima: apagar as duas linhas do pulo, ou trocá-las por `self.assertTrue(Path("/proc/meminfo").exists())`. A sonda S5 só faz sentido em Linux, que é onde o Forge e o CI rodam. Severidade: baixa (disponibilidade do fluxo, sem exposição). Esforço: P. Dono: tech-lead (autor do PR 1264).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, testes afetados um por vez, sondas locais (memfd na própria máquina e cgroups simulados em pasta temporária) e leitura do log do CI. Sem varredura externa e sem mutante local. gitleaks, semgrep e zizmor não se aplicam: o delta não toca segredo nem workflow.
