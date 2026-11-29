---
tipo: qa
contrato: 1
pedido: release-0.48.2
branch: melhoria/marca-0.48.2
commit: c0bd2930967cfa5420ce940934e0f3b6d32ffc70
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: release-0.48.2

- ci: c0bd2930967cfa5420ce940934e0f3b6d32ffc70 verde

Leva da 0.48.2 contra a main (`origin/main..c0bd2930`: 183 arquivos). Passada única, sem rodar a bateria inteira (R-QA, PARECER-LE-O-CI). Os 21 PRs da leva têm parecer próprio no pedido de origem; esta etapa é a marca da versão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão sobe | `plugin.json` `"version": "0.48.2"` (main: 0.48.1); `## [0.48.2] - 2026-11-29` no CHANGELOG | versão igual à da main | passou |
| Versão e CHANGELOG batem | `python3 -m unittest tests.test_changelog tests.test_bancada_versao tests.test_fechar_gh_versao tests.test_forge_check_versao_livre tests.test_textos_ci_custo`: 156 testes, OK | versão ≠ changelog | passou |
| Nenhum fragmento pendente | `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes"; `ls changelog.d` só com README.md | fragmento esquecido | passou |
| CHANGELOG cobre os 21 PRs | a seção [0.48.2] tem 21 entradas (4 Adicionado, 5 Alterado, 12 Corrigido) para os 21 PRs, conferidas pelo conteúdo; só o #995 aparece com número (ver A1) | entrada faltando | passou |
| CI do head verde | `gh pr checks 1023`: bateria (pareceres, passos, python 3.14, verificações longas), suítes 1 a 5 de 5 (python 3.12), catraca e conferência, instalação, árvore já provada, cancela runs: todos pass; os `skipping` são os de push na develop; nenhum pending ou fail | check pendente ou vermelho | passou |
| Nada custa dinheiro (R-CUSTO) | o diff da leva contra a main não toca `.github/` | custo novo | passou |
| Docs coerentes | `forge-check docs --base develop`: "docs: ok", rc=0 | doc inconsistente | passou |

## Cenários e resultado real
- Regras afrouxadas: pelo brief, rótulo `afrouxa-regra` em 995, 996, 1000, 1007, 1009, 1012, 1013, 988 e 1017; marca no título sem rótulo em 1005 e 1010. Não revalidei cada PR (parecer próprio no pedido); a lista vai para a descrição do PR da main.
- Vermelho antes do verde e mutantes por linha de guarda pertencem aos pedidos de origem; esta etapa não muda código de controle.
- Segurança, review e devops têm pareceres próprios, fora deste.

## Achados
- A1 (recomendado) CHANGELOG.md:9 · as entradas da [0.48.2] não citam o número do PR (só o #995), então "cada um dos 21 PRs citado" só se confere pelo conteúdo; citar o número facilitaria a auditoria. Não bloqueia: os fragmentos já nascem sem o número.
