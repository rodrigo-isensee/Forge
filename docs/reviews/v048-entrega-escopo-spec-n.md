---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, volta 2, E14.603)

Revisor: tech-lead, não o autor. Revalidação pelo delta: li só a saída de `forge-check parecer delta docs/reviews/v048-entrega-escopo-spec-n.md`, intervalo `0f1092fa..0951497d`. O código do delta está no commit 0951497d (de cf5543f9 até 0951497d): `bin/forge-check`, `tests/test_forge_check_entrega.py` e as specs `tests/mutantes/v048-entrega-escopo-spec-n{,-2,-3,-4}.json`.

- ci: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f verde

## Parecer
Aprovado. Meu parecer anterior (0f1092fa) não tinha bloqueante. Esta volta resolve, do lado do código, o A1 da segurança e do QA: o texto `tests/hooks` num comentário ou numa string não isenta mais o caso de hook.

- **`le_a_pasta_de_casos` pela árvore sintática:** a regex sobre o texto deu lugar ao `ast`. Só conta uma expressão de caminho: uma âncora (`Path(__file__)` com um só `.parent` / `"hooks"`, `X / "tests" / "hooks"`, `X / "tests/hooks"` ou um nome atribuído a uma delas) seguida de `/ "<pasta>…"` ou de `.glob`. Comentário, docstring e string de dado ficam de fora, e fonte que não compila não lê. A pasta é comparada exata ou com `/` depois, por isso `parecer-velho` não casa com `parecer`.
- **Testes:** `SO_TEXTO` cobre 16 formas de "só texto", com o S7 da segurança. `test_s4_a_s6` grava os testes reais citados nas sondas S4 a S6 e confere que eles não isentam. O controle `test_o_teste_real_que_le_segue_isento` confere que `test_hooks.py` (todas as pastas) e `test_pesado_fila.py` (só `pesado`) seguem isentos. `tests.test_forge_check_entrega` passa à mão no head: 14 testes OK.
- **Guardas e mutantes:** o M7 saiu junto com a regex que ele mutava. Cada guarda nova tem um mutante, do M11 ao M27, nas specs `-2` (8), `-3` (8) e `-4` (3), sem passar de 8 por arquivo. `bin/forge-mutante` rodou nas quatro specs, 1 processo: os 26 mutantes declarados morrem (M1 a M27, sem o M7). O M24 morre por erro, e isso basta.
- **Tamanho (H1):** o item soma 71 linhas a mais e 7 a menos em `bin/forge-check` contra a base 5beee0a5, mais 1 linha em `bin/forge-testes`. Fica dentro do teto.
- **CI:** no PR 1032, todos os checks do head 0951497d estão verdes, com as cinco partes da suíte e a instalação.
