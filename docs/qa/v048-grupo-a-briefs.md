---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-briefs
commit: 80c1f172edcf633068ed7ef064d0c2ba43e2e134
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 grupo A (PR 1134, E14.1338, classe C, 1ª rodada)

Três itens juntos em `bin/forge-check`: RASCUNHO-POR-AGENTE (E14.1261), corpo literal do D2 e BRIEF-SEM-PR-PROVA-PENDENTE (E14.1262), PREVIO-ACEITA-CI-DO-REVISADO (E14.1264), mais o realinhamento de 6 specs de mutante antigas.

- ci: 80c1f172edcf633068ed7ef064d0c2ba43e2e134 verde

`gh pr checks 1134` no head: todos os checks concluídos e verdes, fora `catraca`, `bateria (pareceres)`, `bateria` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo. Suíte local não rerrodada.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RASCUNHO-POR-AGENTE: log por pedido, branch e papel, sem cifrão | `test_rascunho_por_agente.LogsPorAgente.test_duas_branches_tem_logs_distintos_e_sem_cifrao` | duas branches, mesmo papel | passou (falha na base) |
| TMPDIR relativo ou fora da forma cai em /tmp | `LogsPorAgente.test_tmpdir_fora_da_forma_cai_no_tmp` | TMPDIR relativo ou inseguro | passou (falha na base); RPA-M1 morreu |
| Papel ausente ou fora da forma vira autor | `PapelDoLog.test_papel_fora_da_forma_ou_ausente_vira_autor`, `test_papel_na_forma_entra_no_nome` | vazio, papel inseguro | passou (API ausente na base); RPA-M2 morreu |
| Corpo do PR em caminho literal no PQ da catraca | `test_pre_envio_brief.SemPrECorpoLiteral.test_corpo_do_pr_em_caminho_literal`; `test_conformidade_verde.CorpoDoPrNoBrief` | TMPDIR recusado pela conformidade | passou (falha na base); BD2-M4 morreu |
| Branch ou caminho fora da forma de shell fica com marcador | `SemPrECorpoLiteral.test_branch_fora_da_forma_fica_com_o_marcador` | branch com caractere de shell | passou (erro na base); BD2-M1, M2, M5, M6 morreram |
| Sem PR, provas que leem o PR ficam pendentes; com PR ou sem gh, não | `SemPrECorpoLiteral.test_sem_pr_as_provas_do_pr_ficam_pendentes_e_as_outras_nao`, `test_com_pr_ou_sem_gh_nada_fica_pendente` | sem PR, com PR, sem gh | passou (o 1.º falha na base; o 2.º é guarda de regressão, morto pelo BD2-M3) |
| `--previo` com a linha `- ci:` (direta ou via) não pede o CI do head | `test_forge_check_pr.PrevioAceitaOCiDoRevisado` (3 testes), `LeOCiVia`, `LeOCiNoCmdPr` | sha de outro commit, sem a linha | passou; PACR-M1 a M4 morreram |

## Provas
Vermelho (`bin/forge-testes --vermelho 81ac7f1afa6675fe8abb0cab7f9dca4754e966c8 --modulos test_rascunho_por_agente,test_pre_envio_brief,test_forge_check_pr,test_conformidade_verde`), saída 0: `contagem: não prova (passa na base)=151; prova (API ausente)=2; prova (asserção)=5; prova (exceção)=2`. Os testes novos de comportamento provam e nenhum cai no HEAD.

Mutantes dos três itens (`bin/forge-mutante --processos 4` sobre as 3 specs): RPA-M1, RPA-M2, BD2-M1 a BD2-M6, PACR-M1 a PACR-M4, 12 de 12 `morreu`. `--cobertura --base 81ac7f1a`: toda condição Python mudada coberta; a do `leu_o_ci_via` (linha 2454) é isenta, absorvida pela linha 2452 (PACR-M3), aceita por mim.

Realinhamento das 6 specs antigas (mp1311, v0479-forge-check-ci-verde-2, v0481-ci-descendente-parecer, v0481-g3-testes-uma-vez e `-2`, z075-autoconfere-brief), rodadas por pedido: todos `morreu` (mp1311 8, v0479 8, v0481-ci 8, g3-uma-vez 16, z075 6); nenhum sobrevivente nem sem veredito. Os `(erro)` (v0479 M9, M12, M15; g3-uma-vez M13) são morte com controle verde, válida.
