---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-cache
commit: ae9c8b30e9fb57f519a6e3ec3db8ee35a6a5e160
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 PR-1b1 (patch_sem_guarda)

- ci: ae9c8b30e9fb57f519a6e3ec3db8ee35a6a5e160 verde

`gh pr checks 1651` no head: todos os checks concluídos e verdes (suíte 10 partes, teto de pulados, instalação, mutação das 3 specs, catraca e conferência), fora `bateria (espera parecer)`, pendente por esperar este parecer.

## Critério → teste → resultado
Obrigações V1.1b a V1.1e do pedido (a especificação deste PR); testes em `tests/test_versoes_marca_sem_guarda.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| V1.1b nome estrito | `test_f_*` (nomes fora do fullmatch, zero à esquerda, ref aninhada), `test_tag_com_zero_a_esquerda_no_meio`, `test_marca_de_nome_diferente_no_mesmo_sha` | `v0.50.01`, `v0.50.10`, `-rc1`, maiúscula, prefixo aninhado | passou |
| V1.1b versão repetida | `test_b_versao_repetida_entre_as_tags`, `..._entre_as_marcas`, `test_ref_repetida`, `test_versao_repetida_fora_do_intervalo_nao_conta` | duplicata dentro e fora de (atual, ultima] | passou |
| V1.1c mesmo sha40 | `test_d_marca_em_outro_sha`, `test_sha_que_nao_e_sha40` | sha curto, sha diferente | passou |
| V1.1c tag anotada | `test_e_tag_anotada_*` (2), `test_so_a_tag_v_anotada`, `test_so_a_marca_anotada` | `^{}` em uma só ponta, marca no objeto tag | passou |
| V1.1d intervalo (atual, ultima] | `test_a_*`, `test_b_uma_tag_*`, `test_b_a_ultima_sem_marca`, `test_c_*` (2), `test_g_marca_sem_a_tag_v` | última sem marca, tag na atual, marca fora do intervalo | passou |
| V1.1d intervalo vazio | `test_intervalo_vazio_nao_e_sem_guarda`, `test_remoto_sem_tag` | atual igual ou maior que a última, remoto sem tag | passou |
| V1.1d um só ls-remote | `test_h_um_unico_ls_remote` | exatamente 1 chamada | passou |
| V1.1e falha fechada, sem exceção | `test_j_*` (4), `test_j_falha_do_ls_remote` | url inválida, versão atual ilegível, rc!=0, vazia, lixo | passou |
| V1.1e `ultima_versao` igual | `test_i_*` (2) e, no diff da extração de `_maior_tag`, `tests.test_atualizar` e `tests.test_doutor` | marca não entra na última | passou |

As recusas pedidas no brief têm caso próprio: nome, sha, anotada, repetida e intervalo vazio.

## Cenários e resultado real
1. `python3 -m unittest tests.test_versoes_marca_sem_guarda`: Ran 31 tests, OK.
2. Vermelho antes do verde: `bin/forge-testes --vermelho b673bde27 --modulos test_versoes_marca_sem_guarda`
   - saída: `vermelho: base=b673bde27d1e head=ae9c8b30e9fb módulos=test_versoes_marca_sem_guarda`
   - contagem: `não prova (passa na base)=1; prova (API ausente)=30`. O único que passa na base é `test_i_ultima_versao_nao_muda_e_ignora_as_marcas`, de propósito: guarda de não regressão de `ultima_versao`, que já existia.
3. Extração de `_maior_tag`: `python3 -m unittest tests.test_atualizar tests.test_doutor`: Ran 260 tests, OK (skipped=3). Em `ultima_versao` só mudou o retorno de `(None, None)` e do máximo para o helper, com o mesmo resultado; o teste fingido confirma a mesma `ultima` para a mesma saída.
4. Mutantes: 24 em 3 specs (`tests/mutantes/v049-versao-marca-cache.json`, `-2.json`, `-3.json`), 0 equivalentes. `bin/forge-mutante --cobertura --base b673bde27` lista toda linha de guarda do diff como coberta e nenhuma sem mutante. A rodada local foi recusada (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00`; sem `cpu.pressure` no cgroup). Pelo brief, valem os jobs do CI no mesmo sha: `mutação (specs do diff)` das 3 specs e `mutação (lista das specs)`, todos `pass` no run do head ae9c8b30 (checado por `gh run view --json headSha`). Não pude ler o log do job (host de logs fora da rede liberada), então o "todos morreram" vem do status verde do job, não da saída colada.
5. Janela de carga: sem rodada de E2E ou de velocidade neste parecer; `cpu.stat` do cgroup lido no fim com `nr_throttled` crescente, sem efeito no veredito.

## Limites
- Sem achado bloqueante. O parecer não declara segurança (`R-SEGURANCA`): é do portão de segurança.
- A saída dos mutantes não foi colada por falta de execução local e de acesso ao log do CI; se o dono quiser a saída literal, rodar `bin/forge-mutante` com as 3 specs quando a carga baixar.
