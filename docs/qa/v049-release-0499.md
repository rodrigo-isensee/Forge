---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-0499
commit: e26ea159fc0d563c79aebafe9170d40539dd80ba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (marca da 0.49.9, PR 1503, E1.2279)

- ci: e26ea159fc0d563c79aebafe9170d40539dd80ba verde

O run CI do e26ea159 fechou success. O remoto (f9009b7e) só acrescenta docs/reviews/ e docs/security/, e o CI dele também fechou todo verde (o último check, teto de pulados, passou).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 20 fragmentos viram 21 entradas em [0.49.9] | CT-01 (contagem à mão) e tests.test_changelog_contagens | contagem exata, fragmento com mais de uma linha | passou |
| Versão 0.49.9 nos manifestos | CT-02 e tests.test_forge.GuardaDeVersao | plugin.json e dev/plugin.json iguais | passou |
| Plugin de desenvolvimento coerente | tests.test_forge.PluginDeDesenvolvimento | n/a | passou |

## Cenários e resultado real
- CT-01: `git diff --diff-filter=D 4239f5ca e26ea159 -- changelog.d` lista 20 fragmentos apagados, com 21 linhas `- ` somadas (o fragmento de copia-clone-base tem 2 entradas). A seção [0.49.9] do CHANGELOG.md tem 21 entradas. Bate.
- CT-02: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` trazem `"version": "0.49.9"`. O marketplace.json não traz campo de versão, então nada a conferir nele.
- CT-03: `PYTHONPATH=. python3 -m unittest tests.test_changelog_contagens tests.test_forge.GuardaDeVersao tests.test_forge.PluginDeDesenvolvimento` deu `Ran 13 tests ... OK`. Só os afetados; a suíte inteira é a do CI.
- Vermelho antes do verde e mutação: n/a. O diff é só marca de release, sem teste novo nem regra de código.
- Pareceres de segurança e de review: aprovados sem achados, no remoto.
