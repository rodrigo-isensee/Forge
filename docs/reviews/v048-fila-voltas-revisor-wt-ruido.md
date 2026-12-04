---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: 65d4b010bb6ad8dfddafc21323d089f256b206ba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048, VOLTAS-REVISOR-WT-RUIDO (PR 1156, E14.1549), revalidação por delta

Revalidação no head 65d4b010, feita por uma instância diferente da autora. A 1.ª rodada (aprovada em d0e9eb50, E14.1534) está no git; aqui só o delta.

## Delta lido
- `forge-check parecer delta docs/reviews/v048-fila-voltas-revisor-wt-ruido.md` (cópia de `wt/base`): `revalida: sim`, `bin/forge-testes` mudou depois do parecer, base origin/develop 9b5679d; no domínio, `bin/forge-check` e `bin/forge-testes`.
- O delta é o merge da develop 9b5679d6 (commit 65d4b010). `git show --cc 65d4b010 -- bin/forge-testes`: o conflito em `bin/forge-testes:166` foi resolvido pela união, com `test_forge_check_volta` (da develop) e `test_voltas_revisor_wt_ruido` (do item) na tupla `FORGE_CHECK`, nada perdido de nenhum lado. Os dois módulos existem em `tests/`.
- Patch próprio: as linhas alteradas de `git diff e5433f8f d0e9eb50` e de `git diff 9b5679d6 65d4b010` (em `bin`, `tests`, `changelog.d`) são as mesmas, fora a linha da tupla, que difere só pelo `test_forge_check_volta` da develop. O `cmd_pr` do item não mudou; o resto de `bin/forge-check` no delta veio da develop, revisado no PR dele.

## Verificação
- ci: 65d4b010bb6ad8dfddafc21323d089f256b206ba verde
- run 47237142575 (CI do head 65d4b010): `completed success`, com as 10 partes da suíte, instalação, passos, verificações longas, python 3.14 e árvore provada; a Catraca (run 47237142439) também `success`
- suíte: 65d4b010bb6ad8dfddafc21323d089f256b206ba rc=0 módulos=test_testes_tocados,test_voltas_revisor_wt_ruido
- `python3 -m unittest tests.test_testes_tocados`: 217 testes, OK (1 pulado), 226 s
- mutantes não repetidos: as guardas do item (VR-M1 a VR-M3) não mudaram no delta; já tinham morrido em d0e9eb50

## Parecer
Aprovado. O merge resolve o conflito da tupla pela união, e o patch do item é o mesmo já aprovado. O CI do head está verde. O A1 (recomendado) da 1.ª rodada continua valendo e vira cartão nas ideias depois do merge.
