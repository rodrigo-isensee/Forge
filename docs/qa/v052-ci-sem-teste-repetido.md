---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: f727c2269cea54839f508c284f82a42514be58e1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o envio só de parecer não repete a suíte (E900.1205, PR 2015)

- ci: f727c2269cea54839f508c284f82a42514be58e1 verde

CI do head: tudo verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes, e os jobs de push na develop, pulados. O PR já tem o rótulo `afrouxa-regra`.

Volta 1: delta `206c7e1a47484ef38ab25d66d86ba110d1653b29..f727c2269cea54839f508c284f82a42514be58e1`, sobre o parecer anterior (reprovado em `492ff411752b3061b42b15e591baacd6240a0b1e`). Os três achados dele não se reproduzem: A1 (esperava o run com parte já reprovada: cenário 6, sem espera), A2 (vermelho mais novo ignorado: cenário 24, roda) e A3 (comparava os heads, não o merge testado: cenários 25a e 25b, rodam).

afrouxamento real: sim. Contra a develop, a branch dispensa a suíte em casos em que a develop a roda: run aberto com os 11 jobs já verdes ou esperado por até 20 min (cenários 1, 3, 18), rodada do código atrás de outros pareceres (11, 14), rodada mais nova ainda aberta sem nada reprovado (27) e rodada mais nova com os passos vermelhos e a suíte pulada (35). No cenário 27, uma reprovação que chegue depois desta decisão não é vista por este envio. Há casos em que a branch é mais estrita (cenário 9, base do evento velha). O rótulo é decisão do dono.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O-1 parecer com a suíte rodando espera o fim | sondas 1 e 5; `test_rodada_em_curso_e_esperada_e_so_o_verde_dela_vale` | run aberto | passou |
| O-2 rodada verde, fechada ou aberta, vale | sondas 2, 3, 36 e 37 | 11 de 11 jobs | passou |
| O-3 vermelha ou cancelada: a suíte roda | sondas 4 a 8, 12a, 12b, 24, 26, 28, 34; `test_rodada_reprovada_depois_da_prova_roda_a_suite`, `test_parte_reprovada_em_rodada_aberta_encerra_a_espera` | parte ou teto `failure` ou `cancelled` | passou |
| O-4 develop andou: a mistura é testada | sondas 9, 10, 30 | base do evento velha, ponta nova sem rodada | passou |
| O-5 atrás de outros pareceres | sondas 11, 13 a 16, 39, 40 | 9 pareceres vale, 10 não; código no meio não | passou |
| O-6 prazo de 20 min | sondas 17 a 19 | verde no min 20 vale, no 21 não | passou |
| O-7 em dúvida, a suíte roda | sondas 20 a 23, 25a, 25b, 31, 38; `test_merge_de_teste_com_conflito_ou_erro_roda_a_suite`, `test_lista_de_heads_que_falha_depois_da_prova_roda_a_suite`, `test_resposta_de_erro_ou_cortada_depois_da_prova_conta_como_reprovada` | API ilegível ou cortada, sem artefato, conflito, erro de git | passou |
| O-8 mesma mistura já provada | sondas 25c, 29, 36, 37; `test_develop_trazida_sem_mudar_o_merge_de_teste_reaproveita` | merge de teste igual com heads diferentes | passou |

## Cenários e resultado real

Sonda própria (fora do repositório): o `run:` do passo `arvore` de `origin/develop` (359ee7b5e) e do head, com `bash -e`, commits reais de develop e de branch num repositório temporário (o passo monta o merge de verdade), `gh` falso e `sleep` falso que avança o `SECONDS`. "PULA" = `provada=true`. Envio só de parecer em todos; todas as execuções saíram com rc 0.

| # | Cenário | develop | branch |
|---|---|---|---|
| 1 | suíte rodando, verde no min 8 | RODA | PULA, 8 min |
| 2 | rodada fechada verde | PULA | PULA |
| 3 | suíte verde, run aberto | RODA | PULA |
| 4 | fechada vermelha | RODA | RODA |
| 5 | rodando, falha no min 5 | RODA | RODA, 5 min |
| 6 | parte vermelha, run aberto | RODA | RODA, sem espera |
| 7a | cancelada depois de a suíte começar | RODA | RODA |
| 7b | cancelada antes de a suíte começar | RODA | RODA |
| 7c | cancelada antes, sem artefato | RODA | RODA |
| 8 | rodando, cancelada no min 3 | RODA | RODA, 3 min |
| 9 | develop andou, base do evento velha | PULA | RODA |
| 10 | develop andou, parecer anterior já rodou na ponta nova | RODA | PULA |
| 11 | atrás de 3 pareceres sem rodada | RODA | PULA |
| 12a | atrás de 3 pareceres com rodada cancelada antes da suíte | RODA | RODA |
| 12b | o mesmo, cancelada depois | RODA | RODA |
| 13 | código vermelho, parecer do meio verde | PULA | PULA |
| 14 | atrás de 9 pareceres | RODA | PULA |
| 15 | atrás de 10 pareceres | RODA | RODA |
| 16 | código entre a rodada verde e o parecer | RODA | RODA |
| 17 | nunca termina | RODA | RODA, 20 min |
| 18 | verde no min 20 | RODA | PULA, 20 min |
| 19 | verde no min 21 | RODA | RODA, 20 min |
| 20 | status ilegível | RODA | RODA |
| 21 | jobs ilegíveis, run aberto | RODA | RODA, 20 min |
| 22 | na fila, sem artefato | RODA | RODA |
| 23 | run em `waiting` | RODA | RODA |
| 24 | código verde, parecer 1 vermelho, parecer 2 | RODA | RODA |
| 25a | `merge -s ours` da develop, rodada do merge vermelha | RODA | RODA |
| 25b | o mesmo, sem rodada do merge | RODA | RODA |
| 25c | o mesmo, rodada do merge verde | RODA | PULA |
| 26 | rodada mais nova aberta com parte reprovada | RODA | RODA |
| 27 | rodada mais nova aberta, nada reprovado ainda | RODA | PULA |
| 28 | rodada mais nova aberta com parte cancelada | RODA | RODA |
| 29 | junta a develop sem mudar o merge de teste | RODA | PULA |
| 30 | junta a develop nova, sem rodada nessa ponta | RODA | RODA |
| 31 | rodada mais nova com jobs ilegíveis | RODA | RODA |
| 34 | rodada mais nova só com o teto reprovado | RODA | RODA |
| 35 | rodada mais nova com passos vermelhos, suíte pulada | RODA | PULA |
| 36 | 4 pareceres num envio só, código verde | PULA | PULA |
| 37 | 2.º parecer com o run do 1.º (reaproveitado) aberto | RODA | PULA |
| 38 | parecer citado em `tests/` | RODA | RODA |
| 39 | parecer 1 vermelho, parecer 2 verde, parecer 3 | PULA | PULA |
| 40 | o mesmo, com o parecer 2 reaproveitado, parecer 3 | PULA | PULA |

- 12a e 12b: antes pulavam; agora rodam de propósito, porque rodada cancelada mais nova que a prova conta como reprovada.
- Forma real dos jobs cancelados, lida na API: antes da suíte (run 52709836478) a matriz não se expande e só o teto sai `cancelled` com o nome esperado; o filtro o conta. Depois (run 52722147350), partes e teto `cancelled`.
- Merge de teste: `git merge-tree 6cfa03ff01fefebadf907e0fa4762364c83f52ce f727c2269cea54839f508c284f82a42514be58e1` (a base do artefato do run 52804844974) dá `7b572f0d45c4ed31c4153b039962b89cd073c0d4`, a mesma árvore que o CI gravou como testada.
- Junção na develop: o delta não muda o `arvore-envio` nem o `scripts/arvore-testada.py`; o último passo, com a árvore testada, segue saindo no run reaproveitado.

## Testes, vermelho e mutação

- `python3 -m unittest tests.test_ci_workflow` no head: `Ran 91 tests in 54.888s`, `OK`.
- `bin/forge-testes --vermelho 206c7e1a47484ef38ab25d66d86ba110d1653b29 --modulos test_ci_workflow` (saída 0), cabeçalho, linhas que provam (sem o prefixo `tests.test_ci_workflow.`) e contagem:

```
vermelho: base=206c7e1a4748 head=f727c2269cea módulos=test_ci_workflow (restrito por --modulos)
revertidos à base: .github/workflows/ci.yml, changelog.d/v052-ci-sem-teste-repetido.md, scripts/ci-reaproveita.py
mantidos no HEAD: tests/mutantes/v048-ci-sem-repetir-2.json, tests/mutantes/v048-ci-sem-repetir.json, tests/mutantes/v052-ci-sem-teste-repetido-2.json, tests/test_ci_workflow.py
ReaproveitaSoDeEnvioSoDeParecer.test_develop_trazida_sem_mudar_o_merge_de_teste_reaproveita · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_lista_de_heads_que_falha_depois_da_prova_roda_a_suite · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_merge_de_teste_com_conflito_ou_erro_roda_a_suite · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_merge_de_teste_diferente_do_testado_roda_a_suite · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_parte_reprovada_em_rodada_aberta_encerra_a_espera · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_resposta_de_erro_ou_cortada_depois_da_prova_conta_como_reprovada · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_rodada_reprovada_depois_da_prova_roda_a_suite · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=84; prova (asserção)=7
```

- Mutação: a do CI no head, `mutação (specs do diff)` verde nas quatro specs (`v052-ci-sem-teste-repetido`, `v052-ci-sem-teste-repetido-2`, `v048-ci-sem-repetir`, `v048-ci-sem-repetir-2`). Não rodei mutante local (máquina carregada).
- `bin/forge-mutante --cobertura` contra `206c7e1a4` e contra a Base-sha `5aaf8f115`: as linhas de guarda do delta têm mutante; a única `texto sem mutante` (`ci.yml:351`) alimenta o conteúdo do artefato, e quem decide é o nome dele. Cada `de` das quatro specs ocorre uma vez no alvo.

## Fora deste parecer

Acessibilidade e E2E de interface: não se aplicam (sem tela). A espera e a consulta das rodadas mais novas não foram exercitadas no GitHub de verdade, só com `gh` e `sleep` falsos. As medidas do corpo do PR não foram reconferidas nesta volta.
