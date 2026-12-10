---
tipo: qa
contrato: 1
pedido: release-0.49.5
branch: melhoria/release-0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: release-0.49.5

Visão da leva inteira `origin/main..origin/develop` contra a main, no commit da marca (`ac420853`, PR 1370). A leva tem 22 PRs na primeira linha: 20 itens da 0.49.5, a marca e os pareceres da promoção (PR 1374, só docs). O diff `main..ac420853` toca 136 arquivos (`bin/`, `hooks/`, `.github/workflows/ci.yml`, `scripts/`, `tests/`, `docs/`, versão e CHANGELOG). Cada item já tem os três pareceres aprovados; aqui se confere a leva como um todo, sem reler o código item a item.

- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leva sem item sem parecer de QA (E2.2) | conferência dos `docs/qa/v049-*.md` no diff main..marca: 21 arquivos (20 itens e a marca), todos `parecer: aprovado`, `bugs_*` 0/0/0/0, 1 linha `- ci:` cada | item sem parecer ou com bug aberto | passou |
| Leva sem review e sem segurança faltando | `docs/reviews/` e `docs/security/` no mesmo diff: 21 de cada, todos `aprovado` | parecer ausente de um dos três | passou |
| Nenhum bloqueante aberto nos itens | 0 linhas `(bloqueante)` nos pareceres de QA da leva; as 54 linhas de achado são `recomendado` ou já resolvidas (viram cartão, `R-QA`) | bloqueante herdado | passou |
| Suíte inteira verde no commit da marca | check-runs de `ac420853`: `bateria`, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação (python 3.14)`, `teto de pulados (python 3.12)` e as partes 1 a 10 da suíte, todos `success` | interação entre itens que mexem nos mesmos módulos (`bin/forge-check`, `bin/forge-fechar`, `tests/test_forge.py`) | passou |
| Versão e CHANGELOG batem | `plugin.json` 0.49.4 → 0.49.5 e entrada `## [0.49.5] - 2026-12-09` no CHANGELOG, no mesmo diff | versão sem entrada | passou |
| PR da promoção (1372, head `cfb42335`) verde | `gh pr checks 1372`: todos `pass` (`skipping` só nos jobs de push na develop); sem teste de ramo `homolog` pulado | promoção com check vermelho | passou |

## Cenários e resultado real
- Vermelho antes do verde e mutação: feitos por item (cada parecer de QA da leva o registra); a leva soma 28 specs em `tests/mutantes/v049-*.json`. Não rerrodei: o mesmo código passou nos três pareceres e na bateria do CI da marca (`R-QA`, passada única; sem item novo depois da marca).
- Não rerrodei a suíte localmente: o CI do commit da marca basta (PARECER-LE-O-CI).
- Janela de carga: não se aplica, a rodada de QA aqui não mediu velocidade nem E2E.
- Acessibilidade: não se aplica (sem UI na leva).
- Nenhum bug novo em `docs/qa/bugs/`.
