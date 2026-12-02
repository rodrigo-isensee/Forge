---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 7731ecc2efe588d30521d47ade3f782da854dcd0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 LIMPEZA-CANCELA-CATRACA (E14.1395)

## Achados
- A1 (recomendado) tests/test_catraca_rotulo_nao_cancela.py:1 · o docstring do módulo ainda descreve o modelo antigo (unlabeled, edited e push cancelam a rodada); o ajuste das asserções foi mínimo, mas o texto ficou velho. Atualizar depois do merge.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.1395: concorrência da Catraca não cancela em andamento | test_concorrencia_da_catraca_nao_cancela_em_andamento, test_nenhum_evento_cancela_a_rodada | cancel-in-progress literal false, todos os 6 eventos | passou; cai na base |
| Obsoletas só cancela o ci.yml | test_nenhum_passo_cancela_run_da_catraca, test_ha_um_unico_workflow_que_cancela_e_so_o_ci | único workflow com gh run cancel, alvo só ci.yml | passou |
| Catraca não afrouxa (agregador reprova cancelado) | test_agregador_segue_reprovando_cancelado_manual | if: always() e CONFERENCIA = success | passou |
| Grupo único por PR; o evento mais novo decide | test_todo_evento_do_pr_cai_no_mesmo_grupo, test_o_evento_mais_novo_do_rotulo_decide, test_revogacao_ou_edicao_depois_do_rotulo_vence, test_push_com_rotulo_valido_nao_sobrevive_a_revogacao | pendente velha descartada, a última rodada decide | passou; 3 deles caem na base |

## Cenários e resultado real
- Diff lido contra a base 351dd0939: só catraca.yml (uma linha de código, o cancel-in-progress condicional vira false; o resto é comentário), 2 testes, spec de mutantes e fragmento de changelog. Grupo, gatilhos, permissões, jobs e agregador não mudaram: nada na Catraca afrouxa. A rodada em série mantém a decisão do evento mais novo.
- Ajuste de tests/test_catraca_rotulo_nao_cancela.py: só as asserções do modelo antigo (cancela verdadeiro, cancelados e pendente/andamento) viraram o modelo novo; nenhum teste foi removido nem pulado, e os de grupo, agregador e rótulo ficaram iguais. Mínimo, com a ressalva do A1.
- PQ-1 rodado por mim: python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela → Ran 16 tests, OK.
- Vermelho antes do verde: bin/forge-testes --vermelho 351dd0939 --modulos tests.test_catraca_limpeza_nao_cancela,tests.test_catraca_rotulo_nao_cancela → "vermelho: base=351dd093942f head=7731ecc2efe5"; revertidos à base: catraca.yml e o changelog; "prova (asserção)=6", "não prova (passa na base)=10" (guardas de regressão que já valiam). Nenhum teste cai no HEAD.
- Mutação: bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json → "M1 · morreu · .github/workflows/catraca.yml:23" e "M2 · morreu · .github/workflows/obsoletas.yml:49". M1 cobre a única linha de guarda mudada no diff. A --cobertura diz só "não coberto: .github/workflows/catraca.yml" porque a ferramenta não lê YAML (limite dela; o M1 cobre a linha).
- Limite: o comportamento real da fila do GitHub (pendente velha descartada sem job nem check) é afirmado no comentário e modelado no teste, mas só se prova no CI de um PR real. O PR ainda não existe: sem linha ci:, não afirmo CI verde. A suíte inteira fica para o check bateria do PR.
