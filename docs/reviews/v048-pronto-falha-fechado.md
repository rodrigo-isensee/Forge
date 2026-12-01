---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pronto-falha-fechado
commit: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1173, PR 1114: pronto rápido falha fechado)

Escopo: só o diff `e38e7371...e64c40c9` (6 arquivos: `stacks/python/pronto.md`, `stacks/node-react/pronto.md`, `tests/test_prepush_k152.py`, `tests/test_forge.py`, `tests/mutantes/v048-pronto-falha-fechado.json`, `changelog.d/v048-pronto-falha-fechado.md`).

- ci: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5 verde

`gh pr checks 1114` no head e64c40c9: suíte 1/10 a 10/10, instalação, passos, verificações longas, teto de pulados, catraca (conferência) e árvore já provada em `pass`; pendente só `bateria (espera parecer)`, que espera os pareceres.

## O que conferi
- **Falha fechado:** o pronto rápido das duas stacks abre com `git diff --name-only <base> HEAD >/dev/null;`, comando simples sob `set -e`: se o `git diff` falha, o envio para antes de qualquer `[ -n "$(...)" ]` (que mascarava a falha). Os `[ ... ] && ferramenta` seguintes seguem certos: a ferramenta é o último da lista `&&`, e a falha dela ainda barra.
- **`--line-prefix=./`:** conferido à mão num repositório descartável: `git diff --name-only --diff-filter=d A B --line-prefix=./ -- "*.py"` imprime `./-x.py`, `./src/a.py` (a opção depois das revisões é aceita). Está só nos `git diff` cuja saída vira argumento (ruff check, ruff format, mypy; eslint, prettier); os `[ -n/-z ]` continuam sem prefixo, sem efeito na decisão.
- **Valores esperados trocados:** em `tests/test_forge.py` 3 linhas (`ruff check src/...` para `./src/...`), mesma asserção; em `tests/test_prepush_k152.py` as trocas de `src/...` para `./src/...` mantêm cada `assertEqual`. Contagem de `self.assert`: test_forge 1902 antes e depois; test_prepush_k152 46 antes e 61 depois. Nenhuma asserção saiu.
- **Testes novos:** `ProntoFalhaFechado` cobre as duas stacks com git falso que sai 128 só em `diff` (o `merge-base` real continua): sem a guarda, a python sairia 0 e a node-react rodaria só o tsc, então o teste prova o ramo de falha por comportamento. O falso é mais estrito que o caso real (todo `git diff` falha), o que não afrouxa a prova (checklist 12). `PrePushLocalSoMudadosNode` espelha a classe da python; `ProjetoComBase` tira a duplicação sem mudar o setUp da python.
- **Mutantes:** `bin/forge-mutante tests/mutantes/v048-pronto-falha-fechado.json --processos 1` no rev e64c40c9: M1 a M8 `morreu`. Os prefixos de ruff check, ruff format e eslint não têm mutante declarado, mas os testes de valor exato (`./src/...`) os matam do mesmo jeito.
- **Testes afetados rodados:** `python3 -m unittest tests.test_prepush_k152` (21 OK) e `tests.test_forge.PreEnvioDoModelo` (18 OK).
- **Tamanho (H1):** 4 linhas de código nos `pronto.md`, dentro do teto. Changelog em fragmento; `CHANGELOG.md` e versão intocados; o `pre-push.local` protegido do modelo não muda. Neutro (`R-NEUTRO`).
- **Commit:** um só, `fix(stacks): ...` em português, Conventional Commits.

## Parecer
Aprovado. A mudança faz o que o pedido manda (E14.1161, A1 e A2 da segurança no #1106) sem tocar mais nada, com teste de comportamento do ramo de falha nas duas stacks e os mutantes declarados mortos.
