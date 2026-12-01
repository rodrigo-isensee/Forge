---
tipo: qa
contrato: 1
pedido: release-0.48.6
branch: melhoria/v048-marca-0486
commit: effbe75d29bb8ba98279fafc4902830b759f2b82
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: release-0.48.6

Marca da 0.48.6 (PR 1118, E2.2) e a leva inteira `origin/main..head` (21 itens), num parecer só. Sem teste novo: a marca não tem código.

- ci: effbe75d29bb8ba98279fafc4902830b759f2b82 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.48.6 nos dois manifestos | `grep '"version"'` em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`: 0.48.6 nos dois | n/a | passou |
| CHANGELOG: seção 0.48.6 com os 21 fragmentos | seção com 21 linhas `- `; `git diff origin/develop HEAD` apaga 21 fragmentos de `changelog.d/` (sobra `README.md`); 19 ids `E14.n` aparecem no texto e os outros 2 itens (atualizar, agentes) estão por conteúdo | nenhum fragmento perdido | passou |
| `bin/forge-changelog conferir-release` | `ok: changelog.d/ sem fragmentos pendentes` | changelog.d vazio | passou |
| Diff da marca só marca | `git diff --name-only origin/develop HEAD` fora de `changelog.d`: os 2 manifestos e `CHANGELOG.md` | sem código | passou |
| Testes da leva verdes no CI do head | `gh pr checks 1118`: suíte 1/10 a 10/10, passos, pareceres, python 3.14, verificações longas, teto de pulados, catraca (conferência) todos pass | n/a | passou |

## Regras afrouxadas (tabela do corpo do PR 1118 contra `gh pr view`)
Os 21 PRs estão MERGED; os 8 com rótulo `afrouxa-regra` são exatamente os 8 da tabela do corpo: #1098, #1101, #1102, #1105, #1108, #1109, #1113, #1116. Nenhum dos outros 13 tem rótulo. Os dois afrouxamentos reais (#1101 catraca e #1105 invariante R-WIP) citam a decisão do dono com data; os outros seis declaram "sem afrouxamento real (catraca)". Tabela confere.

## Cenários e resultado real
- CT-01 versões: 0.48.6 e 0.48.6.
- CT-02 `bin/forge-changelog conferir-release`: ok.
- CT-03 contagem: 21 entradas na seção e 21 fragmentos apagados.
- CT-04 CI do head: tudo pass; `bateria (espera parecer)` pendente por desenho, espera este parecer (G3).
- Sem vermelho antes do verde nem mutantes: o diff não tem regra de código nem teste novo.
