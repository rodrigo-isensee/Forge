---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-claude-md-versao-ate-9
commit: 5ba421cec2b7b6b3d9c903c74f2ab9a393587602
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: proposta em patch da regra de versao do CLAUDE.md (E14.1328)

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Regra escrita diz o corte no .9 (VERSAO-PATCH-ATE-9) e mantém minor/major | CIUsaOsFragmentos.test_regra_de_versao_do_claude_md_diz_o_corte_no_9 | seis trechos na linha da regra de versão | passou (vermelho na base) |

## Cenários e resultado real
Patch aplicado só numa cópia limpa fora do repositório (git archive em TMPDIR); a trava não barrou.
- Vermelho: teste novo com o CLAUDE.md da base: 3 subtestes falham (VERSAO-PATCH-ATE-9, depois de X.Y.9, X.(Y+1).0), FAILED (failures=3).
- Verde: com o patch inteiro, o teste passa (OK); módulo test_changelog inteiro: 102 testes OK.
- O texto confere com o código: `bin/forge-contador:74` e `bin/forge-changelog:206` citam VERSAO-PATCH-ATE-9.
- Não rodei: suíte completa nem mutação (sem PR; texto de documentação, sem linha de guarda).
