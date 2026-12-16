---
tipo: qa
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1
commit: 4d1093e719d018c5295fcff8239548b74dcca132
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: release-0.50.1 (PR 1565, E1.3)

- ci: 4d1093e719d018c5295fcff8239548b74dcca132 verde

Comentário: o run CI do `4d1093e7` terminou `success`; o do descendente `6fa1187e` (só `docs/reviews/`) também. No `gh pr checks 1565` só `bateria (espera parecer)` está pendente, o que espera este parecer.

## Achados
- A1 (recomendado) CHANGELOG.md:13 · a linha do #1561 na tabela cita só `docs/qa/`; o PR também traz `docs/avaliacoes/auditoria-testes-2611-remocoes.md`; nomeá-lo ao copiar a tabela para o PR da `main` (mesmo ponto do A2 do review).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CHANGELOG com as 15 entradas | CT-01: cada linha dos 15 fragmentos de `4e6ad767` achada literalmente em `CHANGELOG.md`; as linhas `- ` da seção 0.50.1 somam 15 | contagem exata, nenhuma sobra | passou |
| Fragmentos apagados | CT-02: `git diff --diff-filter=D` lista 15 `changelog.d/v049-*.md`; `ls changelog.d` mostra só `README.md` | pasta sem resíduo | passou |
| Versão nos dois manifestos | CT-03: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` de 0.50.0 para 0.50.1, iguais ao topo do CHANGELOG | n/a | passou |
| Testes de versão e changelog verdes | CT-04: CI do head, suíte em 10 partes e bateria verdes; `python3 -m unittest tests.test_forge.AntiDuplicacao` local: 2 testes OK | n/a | passou |

## Cenários e resultado real
- Diff `4e6ad767..4d1093e7`: 18 arquivos, só CHANGELOG, dois manifestos e 15 fragmentos apagados; sem código.
- Tabela das regras afrouxadas: #1561 confere com `gh pr view 1561` (rótulo `afrouxa-regra`); detalhe no A1.
- Teste novo de correção ou de regra: nenhum (release sem código); vermelho antes do verde e mutação não se aplicam.
