---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: 8a7b1fef76a3ff569dcbe0b00e5bc8dfd3773a18
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: rótulo não cancela a Catraca em andamento (E14.1335, PR 1133)

- ci: 8a7b1fef76a3ff569dcbe0b00e5bc8dfd3773a18 verde

`gh pr checks 1133`: tudo `pass` (suíte 10 partes, instalação, pareceres, passos, catraca conferência e espera rótulo); só os `skipping` do push na develop.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Rótulo fora do grupo do código | test_rotulo_nao_entra_no_grupo_da_rodada_do_codigo | labeled/unlabeled x synchronize | passou; vermelho na base |
| Rodada de rótulo não é cancelada, nem por outro rótulo | test_rodada_de_rotulo_nunca_e_cancelada_nem_por_outro_rotulo | dois rótulos seguidos | passou; vermelho na base |
| Código segue cancelando a obsoleta | test_rodada_do_codigo_segue_cancelando_a_obsoleta | opened/synchronize/reopened/edited | passou (guarda de regressão, passa na base) |
| Grupo por PR | test_grupo_continua_separado_por_pr | github.ref | passou (regressão) |
| Rótulo continua disparando | test_rotulo_continua_disparando_a_catraca | types labeled/unlabeled | passou (regressão) |
| Agregador reprova cancelado | test_agregador_segue_reprovando_cancelado | if: always() | passou (regressão) |

## Evidência
- Local: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela` -> 6 testes OK.
- Vermelho: `vermelho: base=81ac7f1afa66 head=8a7b1fef76a3`; 2 provam (asserção); 4 passam na base por serem guardas de regressão do que a mudança preserva (não são teste de correção).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-rotulo-nao-cancela-catraca.json`, M1 a M5 `morreu`, rc 0. As duas linhas mudadas (group e cancel-in-progress) têm M1, M2 e M3. `--cobertura` não lê YAML (diz "não coberto: catraca.yml"); conferido à mão contra o diff.
- Limite: o avaliador do teste simula só as formas de expressão usadas; o comportamento real do GitHub Actions só se confirma em PR vivo.
