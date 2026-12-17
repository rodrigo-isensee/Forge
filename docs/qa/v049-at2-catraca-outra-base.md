---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 5999cc34c37afffc6d6d9c03ed882e4aaab037ed
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-at2-catraca-outra-base (E1.2664, PR 1573, revalidação do delta da volta 1)

CI do head `5999cc34` (lido em `gh pr checks 1573`): suíte 1/10 a 10/10, teto de pulados, instalação, `bateria (python 3.14)`, `mutação (specs do diff)` da spec deste pedido, `catraca` e `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente. O A2 do parecer anterior está resolvido e o A1 só pela metade: a leitura nova cobre o PR aberto e o mesclado, mas não o PR fechado sem merge, que o endpoint por commit não devolve na plataforma real. O CA2 do cartão diz "aberto ou fechado"; o teste passa só porque o falso devolve o fechado.

## Achados
- A1 (bloqueante) bin/forge-fechar:1283 · `commits/<sha>/pulls` não devolve PR fechado sem merge (reproduzi: o PR 1546, fechado, head 7771d4e6, devolve 0). O 2.º PR fechado do CA2 escapa e a rodada dele, que lista este PR, conta. Trocar a leitura por `pulls?head=<dono>:<ref>&state=all` (como o parecer de segurança propõe).
- A2 (bloqueante) tests/test_fechar.py:138 · o falso de `commits/<sha>/pulls` devolve PR fechado, o que a plataforma não faz; os testes de "fechado" passam sem a plataforma. Modelar o endpoint real (sem o fechado) e a lista por branch (com ele), o caso do CA2 só nela e o mutante da leitura nova.
- A3 (recomendado) bin/forge-fechar:1946 · segue do parecer anterior: o passo de promoção chama `checks_do_head_verdes` sem `prova`, e o exigido ainda conta por nome. Fora do escopo do cartão; cartão próprio, sem bloquear.

## Bug
- `docs/qa/bugs/` não ganha arquivo: o defeito é o A1 (severidade alta: o controle do merge da `develop` deixa passar o check de outra rodada de PR fechado sem merge, o caso para o qual o cartão existe), com passos e evidência acima e nas sondas do parecer de segurança do mesmo head. Dono sugerido: o autor do PR, com o falso revisto junto do QA.

## Delta lido (`forge-check parecer delta`, intervalo `b4631c85..5999cc34`, sem o que veio da develop)
Domínio: `bin/forge-fechar`, o fragmento do changelog, a spec de mutantes e três módulos de teste (`test_fechar`, `test_fechar_auto_merge`, `test_fechar_checks_do_head`).
- A leitura de `commits/$remoto_sha/pulls?per_page=100` entrou no bloco da prova da rodada (falha de leitura para, sem merge) e recusa PR de número diferente do deste, em qualquer estado que o endpoint devolva; é o que resolve o PR aberto e o mesclado, não o fechado sem merge.
- O falso do `gh` ganhou `rodadas.json` (o `--jq` do script roda de verdade sobre rodadas com `pull_requests[]`) e `pulls.json`. Sem `pulls.json` o padrão é a lista vazia, então os testes antigos não foram afrouxados: só deixaram de contar a chamada nova como leitura de check-run (filtro `/check-runs?` nos três contadores). Resolvido, mas o `pulls.json` modela mais do que a plataforma devolve (A2).
- Ids de mutante: únicos na spec (`uniq -d` sobre os ids: nenhum repetido); os dois novos do filtro por número existem, cada um com a guarda que mudou.
- Merge da develop: fora do domínio, só conferido que o diff do intervalo o exclui.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA1: dispatch verde de id maior não cobre o PR pendente | `FecharCheckDeOutraRodada.test_bateria_de_dispatch_verde_nao_cobre_a_do_pr_pendente` | id maior de outra suíte | passou (módulo, 26 testes) |
| CA2: o 2.º PR de outra base no mesmo sha, aberto, não vale | `test_a_rodada_de_outra_base_que_lista_o_pr_a_nao_prova_o_cartao_ca2` (lado aberto) | pull_requests[] com dois PRs | passou; cai na base |
| CA2: o 2.º PR fechado sem merge não vale | os testes de "fechado" com `pulls.json` | PR fechado sem merge | passam contra o falso; **reprovado na plataforma real** (A1, A2) |
| CA2: PR mesclado, de número maior ou menor, recusa | `test_outro_pr_mesclado_no_mesmo_sha_tambem_recusa`, `test_outro_pr_de_numero_menor_tambem_recusa` | estado e ordem do número | passaram; caem na base |
| Só o próprio PR no sha e a rodada dele mescla | `test_so_o_proprio_pr_no_sha_e_a_rodada_dele_mescla` | caminho feliz com filtro real | passou |
| Rodada de outra base que lista só ela, e dispatch ou workflow alheio, não cobrem | `test_rodada_de_outra_base_que_lista_so_ela_nao_cobre_os_exigidos`, `test_rodada_de_dispatch_ou_de_workflow_alheio_nao_conta_no_filtro_real` | efeito do filtro | passaram (já passavam na base: guardam o filtro da volta 0) |
| Leitura dos PRs do sha que falha (HTTP 502) para sem merge | `test_leitura_dos_prs_do_sha_que_falha_para` | erro de API | passou; cai na base |
| A leitura nova pede o commit certo e só leitura | `test_leitura_dos_prs_do_sha_pede_o_commit_e_so_leitura` | forma da chamada | passou; cai na base |
| Regressão do passo 6 e do prazo único | demais testes de `test_fechar_checks_do_head`, `test_fechar`, `test_fechar_auto_merge` | regressão | passaram (CI 10/10) |

## Cenários e resultado real
- Vermelho rodado por mim: `bin/forge-testes --vermelho b4631c85fde0f7dcd43fe0f5e806835257257492 --modulos test_fechar_checks_do_head`, rc=0. Saída: `vermelho: base=b4631c85fde0 head=5999cc34c37a módulos=test_fechar_checks_do_head (restrito por --modulos)`; `contagem: não prova (passa na base)=21; prova (asserção)=5`. Os 5 testes novos provam (H=ok, B=falha).
- Módulo rodado à mão no head: `python3 -m unittest discover -s tests -p test_fechar_checks_do_head.py`: 26 testes, OK (passa contra o falso, o que não prova o A1).
- Prova do A1 na API real (só leitura): `gh api 'repos/{owner}/{repo}/commits/7771d4e6af096e7d9fc029d523e8eddd9c71c3e5/pulls?per_page=100' --jq length` devolve 0, e `gh pr view 1546` mostra o PR CLOSED com esse head em `develop`.
- Mutação: `bin/forge-mutante tests/mutantes/v049-at2-catraca-outra-base.json --base b4631c85fde0f7dcd43fe0f5e806835257257492` não rodou aqui duas vezes (semáforo da máquina recusou: load1/nproc 1.00 acima do teto 0.75; nada executado, nem verde nem vermelho). O check do CI `mutação (specs do diff)` passou no head (4m57s), mas a lista não cobre a leitura correta do PR fechado, que ainda não existe.
- Janela de carga: `cpu.pressure` não existe nesta máquina; não há E2E nem medida de velocidade neste pedido.
- Head remoto andou para `4bc912aa` só com pareceres (review e segurança) em docs/; o `commit:` fica no Revisar-sha `5999cc34`.
