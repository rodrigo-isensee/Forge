---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 4411676525d039ea7e730ebfee51d5e895672b5d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-28
---
# QA: v049 fechar-promocao-prova-da-rodada (E1.4232, PR 1889)

- ci: 4411676525d039ea7e730ebfee51d5e895672b5d verde

afrouxamento real: não. O filtro pela rodada provada agora vem antes do descarte da execução superada: o conjunto julgado dos exigidos só ganha execuções fora de `success` que antes um verde de fora tirava da conta. A releitura do PR no P6 que falha para antes do merge. Nenhum caso que parava passou a mesclar.

Delta julgado: `7171db7a..4411676` em `bin/forge-fechar`, testes, mutantes e changelog. Os dois achados do parecer anterior estão atendidos: as paradas sobre a rodada dizem o próximo passo, e a parada de dois PRs no commit não manda mais reabrir. Sobram duas combinações estreitas em que o passo indicado não basta; as duas param sem mesclar.

## Achados
- A1 (recomendado) bin/forge-fechar:1512 · PR de promoção fechado na espera, com check vermelho ou leitura falha: a parada manda repetir sem reabrir; o P5 abre outro PR no mesmo commit e a marca trava (só outra marca serve). Contraria o changelog. Visto no código; sem teste.
- A2 (recomendado) bin/forge-fechar:1486 · Base trocada com check pendente ou ausente: o prazo estoura em "acompanhe o PR" e não manda corrigir a base; `gh pr edit --base` só sai na parada após a espera. Repetir para no P5, que mostra a base errada. Visto no código; sem teste.

## Paradas e próximo passo
| Parada | Passo indicado | Prova | Funciona |
|---|---|---|---|
| check-runs, rodadas, PRs ou PR ilegíveis | conferir `gh auth status` e repetir | `test_cada_parada_sobre_a_rodada_diz_o_proximo_passo` | sim com o PR aberto; A1 com o PR fechado |
| head também de outro PR | outro commit; reabrir não resolve | o mesmo | sim |
| exigido ou outro check vermelho | ler o log; outro commit, ou rodar de novo | o mesmo | sim com o PR aberto; A1 com o PR fechado |
| prazo com check pendente ou sem rodada | acompanhar o PR; fechar e reabrir se não houve rodada | o mesmo | sim (`ci.yml` reage a `reopened`); A2 se a base mudou |
| PR fechado, na espera ou no merge | reabrir antes de repetir | o mesmo | sim |
| base ou head trocados após a espera | `gh pr edit --base homolog`, ou apagar o ramo | o mesmo (base); head só pela causa | sim, pela leitura do P4 e do P5 |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| verde de fora não esconde o vermelho do PR no P6 | `test_verde_de_fora_nao_esconde_o_vermelho_do_pr` | `failure` e `cancelled`, push cancelado ou verde | passou |
| o mesmo no passo 6 | `test_verde_de_fora_nao_tira_da_conta_o_cancelado_do_pr` | `cancelled` do PR com verde alheio mais novo | passou |
| superada pelo próprio PR segue saindo da conta | `test_cancelado_superado_pelo_verde_ou_pulado_do_proprio_pr_mescla` | superada por verde, por pulado, cancelado de fora | passou |
| toda parada diz o próximo passo | `test_cada_parada_sobre_a_rodada_diz_o_proximo_passo` | 11 paradas | passou |
| releitura do PR que falha tem causa própria | `test_pr_que_mudou_de_base_ou_de_head_ou_ilegivel_nao_mescla` | base, head, leitura | passou |

## Cenários e resultado real
- Testes da volta no head, pelo `unittest`, com o `gh` falso: `Ran 3 tests in 60.508s`, `OK` (promoção) e `Ran 2 tests in 21.476s`, `OK` (passo 6).
- CI do head revisado: suíte nas 10 partes, `bateria (passos)`, `bateria (verificações longas)`, python 3.14, instalação, teto de pulados, `catraca` e a mutação das duas specs do diff em `success`; fora `bateria (pareceres)` e `bateria`, que esperam o parecer.
- `forge-mutante --cobertura --base 7171db7a`: as linhas de guarda saem `coberta`; as demais linhas mudadas saem `texto sem mutante`.

## Não verificado
- Vermelho antes do verde desta volta, localmente: `forge-testes --vermelho` não aceita `-k` e rodaria o módulo inteiro, e o brief limitou a rodada aos testes novos. A spec `tests/mutantes/v049-fechar-p6-prova.json`, verde no CI, cobre quatro dos cinco testes; para `test_verde_de_fora_nao_tira_da_conta_o_cancelado_do_pr` não há prova própria de vermelho aqui. O log do job de mutação não foi lido.
- A1 e A2 saem da leitura do código, sem reprodução: nenhum teste do PR monta essas combinações.
- Nenhuma promoção real. O `pull_requests[]` e a base das rodadas em um PR aberto de verdade não foram conferidos na plataforma.
