---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 98b35926a15e5ed854e21eae720b722cb689881d
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 (E1.1070), PR 1340, PR-2 do desenho catraca-aprovado-forjado (job `pareceres` grava publicacoes.json)

- ci: 98b35926a15e5ed854e21eae720b722cb689881d verde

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

## Cenários e resultado real
- Afetados, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_ci_workflow` 30 testes OK; `tests.test_ci_local` 78 testes OK (A2 da volta anterior corrigido).
- Vermelho antes do verde: `bin/forge-testes --vermelho a26f36fb88047a8c3a92c5e9fcbcc18b32ced152 --modulos test_ci_workflow`: `vermelho: base=a26f36fb8804 head=98b35926a15e`; `contagem: não prova (passa na base)=18; prova (asserção)=2; prova (exceção)=10`. Os testes novos provam, menos `base_que_nao_declara_nao_recebe` (guarda do recuo, verde também na base); os demais "não provam" são testes antigos do módulo.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-catraca-publicacoes-ci.json`, 14 na spec): PC-M1 a PC-M14 todos `morreu`, rc=0. A1 da volta (argv) é PC-M14 e A7 é PC-M2.
- Cobertura (`bin/forge-mutante --cobertura --base a26f36fb88047a8c3a92c5e9fcbcc18b32ced152`): 14 linhas `coberta`; sai `sem mutante · .github/workflows/ci.yml:729 · extra=()`: a guarda do `grep -q -e '--publicacoes'` sobre o `--help` não tem mutante (A1 abaixo).
- Sonda à mão (cópia em scratchpad, branch intocada): trocar a condição da linha 729 por `if true` e por `if false` faz `PassaPublicacoesSoSeOScriptDeclara` cair nas duas vezes (`FAILED (failures=1)`). O teste protege; falta só declarar o mutante.
- Revalidação (`forge-check parecer delta`): lido o delta do passo do `ci.yml` (`--slurpfile` por arquivo, `jq -e type == array`, log de commits e segundos), `test_ci_local` e spec v047 ajustados às permissões novas, `sem_manutencao` no `git` do teste e a spec v049 nova.
- Desvios do autor: `pull-requests: read` (leitura de `pulls/n/commits`) e 229 linhas (41 no ci.yml): aceitos pelo review; sem objeção de QA. `actionlint` e `zizmor` ausentes na estação: ficam para o devops.
- Suíte inteira: no CI do PR. `gh pr checks 1340` no head 98b35926: tudo `pass` fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono; `skipping` só nos jobs de push na develop.

## Achados
- A1 (bloqueante) tests/mutantes/v049-catraca-publicacoes-ci.json:1 · falta mutante para a guarda do grep sobre o --help (.github/workflows/ci.yml:729, "sem mutante" na cobertura). Declare dois (if true e if false) com os 2 testes de PassaPublicacoesSoSeOScriptDeclara; sondei à mão e ambos caem.

## Bugs
Nenhum (0). A reprovação é só o mutante declarado que falta (R-QA, um mutante por linha de guarda mudada).
