---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/marca-0.48.1
commit: d430ed4d9b2814c138d46a3f6fbfa0dbc252661b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: marca da 0.48.1 (#989) e da versão inteira desde a v0.48.0

- ci: d430ed4d9b2814c138d46a3f6fbfa0dbc252661b verde

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CHANGELOG cobre os itens até c6edfe25 (1.ª rodada, head 9b015044) | 27 fragmentos apagados no diff, 28 entradas novas em `## [0.48.1]` (um fragmento com 2 entradas); conferi os 63 commits de v0.48.0..c6edfe25: cada PR de item tem entrada | nenhum fragmento sobrando | passou |
| Nenhum fragmento para trás | `ls changelog.d` só `README.md`; `bin/forge-changelog conferir-release`: "changelog.d/ sem fragmentos pendentes" (rodado no head 78bc9200) | pasta sem fragmentos | passou |
| Versão bate e não subiu no delta | `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.48.1; diff deles entre 9b015044 e 78bc9200 vazio | dois manifestos iguais | passou |
| Testes de changelog | `python3 -I -m unittest discover -s tests -p 'test_*changelog*.py'` no head 78bc9200: 101 testes OK | n/a | passou |
| Delta: develop trazida sem conflito | `git merge-base --is-ancestor origin/develop HEAD`: ancestral (merge 51850bed traz #985, #986, #983) | base atualizada | passou |
| Delta: 3 fragmentos anexados à 0.48.1 | diff do CHANGELOG entre 9b015044 e 78bc9200: 3 entradas novas em `## [0.48.1]` (data ASCII E14.127/E14.134, forge-fechar E14.105, forge-mutante E14.129); a seção passa a 31 linhas, 30 itens (decisão técnica do Jarvis no pedido; o passo 1c do forge-fechar exige a árvore sem fragmento pendente) | corte da seção | passou |
| Delta: sem rótulo afrouxa-regra nos 3 | `grep -ci afrouxa` no diff do CHANGELOG: 0 | n/a | passou |
| Volta 2: PR 987 anexado à 0.48.1 | `forge-check parecer delta` 78bc9200..d430ed4d: no domínio só `CHANGELOG.md` (+1 linha em Adicionado, bin/forge-abrir-pr, E14.159) e o fragmento `changelog.d/v048-abrir-pr.md` apagado; merge da develop ancestral, sem conflito; seção `[0.48.1]` com 32 linhas, 31 itens; versão 0.48.1 nos dois manifestos; `forge-changelog conferir-release`: sem fragmentos pendentes; 101 testes de changelog OK; `grep -ci afrouxa` no diff: 0 | seção sem fragmento pendente | passou |

## Cenários e resultado real
Revalidação do delta (`forge-check parecer delta`: no domínio só o `CHANGELOG.md` e o fragmento removido, mais o que veio da develop, já aprovado nos pareceres dos 3 PRs). Sem teste novo meu; vermelho antes do verde e mutação não se aplicam ao delta (só changelog).

Volta 2 (delta 78bc9200..d430ed4d): só changelog mais o que veio da develop (#987, aprovado no PR dele); sem teste novo meu.

CI do head (`gh pr checks`, run do sha d430ed4d, conferido por `gh run view`): verdes `bateria`, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, as 5 partes `suíte (python 3.12, parte n/5)`, `instalação (python 3.14)`, `teto de pulados`, `catraca`, `catraca (conferência)` e `árvore já provada na develop`. Os `skipping` são jobs de push na develop.
