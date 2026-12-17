---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: a652760660440012e54c57869965e12d2623aad7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, E1.2600 (PR 1564, revalidação da volta 1)

## Achados
- A1 (bloqueante) bin/forge-contador:24 · o `$` depois de `release-\d[\w.]*` põe de volta como item 5 PRs de release reais da develop (#1344, #1346, #1046, #1048, #562; nomes como release-0.49.4-com-1341, release-0-48-3), que consomem fragmentos e entram no P50 (S2). Tire a âncora `$`: `[/-]release-\d`.
- A2 (recomendado) tests/test_forge_contador.py:659 · o teste de release só usa nomes que terminam na versão; inclua um nome com sufixo depois da versão (release-0.49.4-com-1341, release-0-48-3) para travar o A1.

## Sondas
- S1 · `bin/forge-contador --inicio --ref 9ea930c4` (merge do PR 1375) · espera: `inicio: #1375 <m> min` e 1 item · obtido: `inicio: #1375 321 min` e `inicio-develop: 1 itens, valores: #1375=321` (A1 da 1.ª rodada resolvido)
- S2 · `bin/forge-contador --inicio --ref 0e6c434b` (merge do PR 1344, branch release-0.49.4-com-1341, que só apaga fragmento) · espera: #1344 fora, 17 itens · obtido: `inicio: #1344 33 min` e `inicio-develop: 18 itens` (no a1411904, 17 itens)

## Parecer
Reprovado por A1, defeito provado na história real (`R-REVIEW`): a correção do A1 da 1.ª rodada trocou o falso negativo por um falso positivo, e release passa a ser medida como item.

Delta lido (H3): `forge-check parecer delta docs/reviews/v049-metrica-inicio-develop.md`, intervalo 4b487274..a6527606, no domínio `bin/forge-contador`, `tests/test_forge_contador.py`, `tests/mutantes/v049-metrica-inicio-develop-2.json` e `-3.json` (de 4b48727 a a1411904 só entraram pareceres). Também li o ajuste da especificação em `docs/kanban/metrica-inicio-develop.md` (linhas 6 e 76), que acompanha o código.

- RAMO_FORA (linha 24): classifiquei com a regex nova os 39 merges da first-parent de `origin/develop` com "release" no assunto. Saem 28; ficam 11 como item, dos quais 5 são releases (sem fragmento próprio, o diff de #1344, #1046 e #562 apaga `changelog.d/` e mexe no `CHANGELOG.md`). Com `[/-]release-\d`, sem `$`, saem 33 e ficam só os 6 itens de verdade (#1375, #1361, #1360, #1357, #1332, #1109). A regra 0 fragmentos esconde o efeito no S2, porque o merge da release deixa `changelog.d/` vazio.
- t0 ilegível (linhas 134 a 137): o `try` cobre só o `fromisoformat` do t0, e o item sai `não medido (data ilegível)`, sem traceback. O teste monta o commit cru com fuso +2500 e confere as duas linhas. Certo.
- 0 fragmentos (linha 174): `if frag and ...` segue o item 4.9 da especificação, ajustado no mesmo delta, e o teste novo cobre o caso. Certo.
- Mutantes: as specs `-2.json` (as duas guardas da linha 174 realinhadas) e `-3.json` (três guardas novas: a âncora da release nos dois sentidos e o `except ValueError` do t0) têm um mutante por linha de guarda mudada e apontam o teste do ramo de falha. Cito o CI: os 4 jobs `mutação (specs do diff)` passaram no head. Depois do A1, a spec da âncora muda junto com o `de`.
- Suíte do item: `python3 -m unittest tests.test_forge_contador`, 73 testes, OK no head.

- ci: a652760660440012e54c57869965e12d2623aad7 verde
Run 49942830833 com o head a652760: todos os checks verdes, fora `bateria (espera parecer)`, que espera o parecer.
