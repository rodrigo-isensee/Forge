---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 0b708abf400586bea4dca055823570f944315918
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 (E1.1070), PR 1340, PR-2 do desenho catraca-aprovado-forjado (job `pareceres` grava publicacoes.json), volta 3

- ci: 0b708abf400586bea4dca055823570f944315918 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A5: status de outra conta segue no JSON e não vale (a dona é decidida pelo script) | `PublicacoesDoPr.test_a5_status_de_outra_conta_segue_no_json_e_nao_vale` | conta diferente da dona | passou; vermelho na base |
| Legítimo da dona vale; só os campos do contrato | `test_legitimo_da_dona_vale_e_so_com_os_campos_do_contrato` | campos extras da API cortados | passou; vermelho na base |
| A8: leitura que falha derruba, sem JSON velho (commits, statuses, comentários) | `test_a8_leitura_que_falha_derruba_sem_json` | erro de API nas 4 leituras | passou; vermelho na base |
| A8: 3 páginas cheias = truncamento; 2 não | `test_a8_tres_paginas_cheias_sao_truncamento_e_duas_nao` | 100 itens por página, teto de 3 | passou; vermelho na base |
| A8: sha fora da forma não vira caminho da API | `test_a8_commit_fora_da_forma_nao_vira_caminho_da_api` | `../x` | passou; vermelho na base |
| A8/A7: resposta que não é lista (inclui objeto de objetos) derruba | `test_a8_resposta_que_nao_e_lista_derruba`, `test_a7_pagina_que_e_objeto_de_objetos_derruba` | forma da página | passou; vermelho na base |
| A1: 3 comentários de 60 mil caracteres não estouram o argv | `test_a1_comentarios_grandes_nao_estouram_o_argv` | 65536 do GitHub, 128 KB do argv | passou; vermelho na base |
| A6: o log mede commits e segundos | `test_a6_mede_commits_e_tempo_no_log` | n/a | passou; vermelho na base |
| Contextos do filtro = lista fechada | `test_contextos_do_filtro_sao_os_da_lista_fechada` | contexto fora da lista | passou; vermelho na base |
| Permissões só de leitura; script sem token | `test_job_so_le_com_as_permissoes_de_leitura` | escrita | passou; vermelho na base |
| CA5: `--publicacoes` só vai se o `--help` da base declara | `PassaPublicacoesSoSeOScriptDeclara` (2 testes) | base sem a opção (argparse estrito) | passou (o "não declara" passa também na base, como esperado) |

## Cenários e resultado real (volta 3, head 0b708abf)
- Delta d76871e8..0b708abf no domínio do QA: `ci.yml` (HEAD_SHA no env; `[ length -lt 250 ]` falha fechado; `index($h) != null` exige o head na lista), `tests/test_ci_workflow.py` (3 testes em `PublicacoesDoPr`: 300 commits derruba, lista sem o head derruba com poucos commits, 249 com o head passa) e a spec `v049-catraca-publicacoes-ci-a1.json`.
- Cobertura (`--cobertura --base d76871e8`): linhas 700 e 701 `coberta` (PA-M1 a PA-M4); a linha 678 (`HEAD_SHA:` no env) sai `texto sem mutante`, sem decisão: é declaração de variável, e a remoção dela é morta por PA-M3 e PA-M4 (head vazio nunca está na lista).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-catraca-publicacoes-ci-a1.json --base d76871e8 --processos 1`; as duas primeiras tentativas foram recusadas pela carga, a terceira rodou): `base=d76871e85fefb5083cd532f7455ac04f72fdd37a mb=d76871e85fefb5083cd532f7455ac04f72fdd37a rev=0b708abf400586bea4dca055823570f944315918`; PA-M1 e PA-M2 (`ci.yml:700`) `morreu`; PA-M3 e PA-M4 (`ci.yml:701`) `morreu`. Todos mortos.
- Afetados: `python3 -m unittest tests.test_ci_workflow.PublicacoesDoPr` com `FORGE_SUITE_PROCS=1`: 14 testes, OK.
- Vermelho: cada guarda nova cai sob o mutante que a desfaz (PA-M1 a PA-M4), então os 3 testes novos não passam sem o código novo.
- Suíte inteira: no CI. Check-runs do commit 0b708abf: suítes 1/10 a 10/10, `bateria (pareceres/passos/python 3.14/verificações longas)`, `instalação`, `teto de pulados`, `catraca (conferência)` e `(conferência verde, falta rótulo)`, `árvore já provada` todos `success`; `bateria (suíte verde, falta parecer)` espera este parecer e a `catraca` espera o rótulo; `skipped` só nos jobs de push na develop.

## Bugs
Nenhum (0).
