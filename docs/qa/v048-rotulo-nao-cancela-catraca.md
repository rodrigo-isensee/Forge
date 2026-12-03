---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: b098de10b367b98842e9449cd472adbee282c6ee
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: rótulo não cancela a Catraca em andamento, revalidação da volta 1 (E14.1351, PR 1133)

- ci: b098de10b367b98842e9449cd472adbee282c6ee verde via 97cdba0757320b29eb841dca726fcfe451c599ca

Run 46871240903 no head 97cdba07 (descendente; o diff dele contra b098de10 é só docs/reviews/ e docs/security/): suíte 10 partes, passos, instalação, verificações longas, pareceres, python 3.14, teto de pulados, catraca (conferência e espera rótulo), todos `pass`. `bateria` e `catraca` dependem dos pareceres e do rótulo e ficam fora do veredito.

## Delta (volta 1)
Grupo único por PR (`catraca-${{ github.ref }}`); só `labeled` não cancela (`cancel-in-progress: ${{ github.event.action != 'labeled' }}`); `unlabeled`, `edited`, push e demais cancelam, então a revogação vence. O arquivo de teste passou de 6 para 11 testes, com o modelo da fila; os mutantes, de 5 para 10.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| labeled não cancela a rodada em andamento | test_labeled_nao_cancela_a_rodada_em_andamento | labeled x demais | passou; vermelho na base |
| Evento mais novo decide (rótulo velho não vence) | test_o_evento_mais_novo_do_rotulo_decide | labeled pendente x unlabeled/edited | passou; vermelho na base |
| Comentário não afirma rodadas paralelas | test_comentario_nao_afirma_rodadas_paralelas | texto do workflow | passou; vermelho na base |
| Revogação ou edição depois do rótulo vence; push com rótulo não sobrevive à revogação | test_revogacao_ou_edicao_depois_do_rotulo_vence, test_push_com_rotulo_valido_nao_sobrevive_a_revogacao, test_o_ultimo_evento_sempre_e_a_rodada_que_decide (modelo da fila) | ordem dos eventos | passou; passam na base (guarda de regressão), morrem sob M9 e M10 |
| Demais eventos cancelam a obsoleta | test_os_demais_eventos_cancelam_a_obsoleta | opened, synchronize, reopened, edited, unlabeled | passou (regressão) |
| Todo evento do PR no mesmo grupo; PRs separados | test_todo_evento_do_pr_cai_no_mesmo_grupo, test_grupo_continua_separado_por_pr | github.ref | passou (regressão) |
| Rótulo continua disparando; agregador reprova cancelado | test_rotulo_continua_disparando_a_catraca, test_agregador_segue_reprovando_cancelado | types; if: always() | passou (regressão) |

## Evidência
- Local: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela` -> 11 testes OK.
- Vermelho: `vermelho: base=81ac7f1afa66 head=97cdba075732`; 3 provam (asserção), 8 passam na base (guardas de regressão e do modelo da fila).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-rotulo-nao-cancela-catraca.json`: M1 a M10 `morreu`, rc 0. As duas linhas de guarda mudadas (group e cancel-in-progress) têm M1 a M5, M8, M9 e M10; conferido à mão contra o diff (`--cobertura` não lê YAML).
- Limite: o modelo da fila simula as semânticas documentadas do GitHub Actions; o comportamento real (pendente substituída por pendente mais nova dentro do grupo) só se confirma em PR vivo.
