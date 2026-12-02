---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-claude-md-versao-ate-9
commit: 791cceb5370de1e98cdb085b874af3ba019e1410
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: proposta em patch da regra de versao do CLAUDE.md (E14.1328)

- ci: 791cceb5370de1e98cdb085b874af3ba019e1410 verde (gh pr checks 1137: todos pass fora os skipping de push na develop; rótulo afrouxa-regra posto)
- Revalidação E14.1392 (head 791cceb5): o delta desde 37ddb1fa são só 3 pareceres (qa, review, security); nenhum arquivo de código ou teste mudou, então o vermelho e o verde acima seguem valendo.
- Revalidação E14.1376 (head 37ddb1fa, só o delta): o diff do commit do dono (3 arquivos: .claude/CLAUDE.md, changelog.d, tests/test_changelog.py) tem linhas +/- idênticas às do patch aprovado docs/propostas/v048-claude-md-versao-ate-9.patch; nada mais mudou fora de pareceres. Vermelho e verde do teste já provados acima.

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
