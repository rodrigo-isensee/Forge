---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-corte-barato
commit: 4951794e77e62cb895eb734df1bbe8df02c7bd62
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-testes-corte-barato

PR 1325, cartão FORGE-TESTES-AFETADOS-DEIXA-DE-FORA-TESTE-BARATO (E1.983, revisão E1.992), no head 4951794e.

- ci: 4951794e77e62cb895eb734df1bbe8df02c7bd62 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Diff em bin/ que roda git leva test_ambiente_git, só ele a mais | test_diff_em_bin_que_roda_git_leva_o_barato_e_so_ele_a_mais | sem o arquivo do barato | passou |
| hooks/ e scripts/ (lista Python e shell) | test_hooks_e_scripts_que_rodam_git_tambem | n/a | passou |
| Diff só em docs não leva | test_diff_so_em_docs_nao_leva | texto de git em doc | passou |
| Arquivo que não roda git não leva | test_arquivo_de_bin_que_nao_roda_git_nao_leva | comentário/eco | passou |
| Sem duplicar | test_o_barato_no_diff_aparece_uma_vez | barato também no diff | passou |
| Regra do MAPA não perde vaga | test_a_regra_do_mapa_nao_muda | limite de 1000 | passou |
| Arquivo apagado ou binário não derruba | test_arquivo_apagado_ou_ilegivel_no_diff_nao_derruba | ilegível | passou |
| Comando inteiro diz limite e plano | test_afetados_acima_do_limite_lista_o_barato | acima do limite | passou |

## Cenários e resultado real
- Delta, um por vez com FORGE_SUITE_PROCS=1: `python3 -m unittest tests.test_forge_testes_corte_barato` 9 OK; `tests.test_afetados_catraca_custo` 22 OK.
- Vermelho: `bin/forge-testes --vermelho 02765407c9d4 --modulos test_forge_testes_corte_barato` → `vermelho: base=02765407c9d4 head=4951794e77e6`; 4 provam na base (mapa, bin, hooks/scripts, comando); 5 passam na base por serem guardas negativas (docs, sem git, uma vez, sem arquivo, ilegível), cobertas pelos mutantes M1 a M5.
- Mutação: `bin/forge-mutante tests/mutantes/v049-testes-corte-barato.json` rc=0: M1, M2, M3 (erro com controle verde), M4, M5 morreram. `--cobertura --base 02765407c9d4`: linhas 768, 788, 789 cobertas por M1, M4, M5; a 771 (except) por M2 e M3.
- Custo: o barato (20 testes, uns 55 s) só entra quando o diff toca arquivo de bin/, hooks/ ou scripts/ que roda git; o custo vale, pois o defeito do #1132 estava em tests/test_vigiar_ci.py, e bin/forge-vigiar-ci roda `["git", "rev-parse", ...]`, que o gatilho pega.
- Suíte inteira no CI: `gh pr checks 1325` tudo verde no head, fora `bateria (espera parecer)`, que aguarda este parecer.
