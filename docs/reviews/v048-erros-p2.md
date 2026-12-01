---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 5868ab882f2763bf6562326b10016b71f3d737a6
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (erros-p2, P2 de erros-pela-ferramenta, PR 1102, revalidação da volta 2, E14.1152)

Revalidação (H3): li só `forge-check parecer delta docs/reviews/v048-erros-p2.md`, intervalo `a9e9a98c..5868ab88`, domínio código e testes: `bin/forge_erros.py`, `tests/test_forge_erros.py` e a spec `tests/mutantes/v048-erros-p2-6.json`. O `forge-check proximo v048 --etapa E14.1152` recusou a etapa de 4 dígitos (defeito conhecido); segui o brief.

## Verificação
- ci: 5868ab882f2763bf6562326b10016b71f3d737a6 verde
- `gh pr checks 1102` no head 5868ab88 (runs 46701779385 e 46701877381): suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_forge_erros`: 49 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-erros-p2-6.json` sozinha: 8 de 8 `morreu`, M42 (`split("\n")` para `splitlines()`, :276) e M43 (CR traduzido em quebra, :174) entre eles. Com a `-4.json` junto, o conjunto é recusado (A1).
- `bin/forge-mutante --cobertura --base a9e9a98c`: saída 0, toda condição do delta coberta.
- Tamanho (H1): `git diff --numstat df18e74d..5868ab88 -- bin/`: 148 linhas a mais e 2 a menos em `bin/forge_erros.py`, 150 no total, no teto.

## Delta da volta 2 (sonda S2 da segurança)
- `_git` (:170-174) roda o git em bytes e decodifica só o stdout com `errors="replace"`, sem a tradução de quebra do modo texto: um CR solto dentro da linha `+` não vira mais fim de linha. O stderr ficou em bytes; nenhum chamador o lê (o `git grep` da :252 e o `merge-base`/`diff` da :267-271 usam só `returncode` e `stdout`), então não há uso de `str` quebrado.
- O laço do diff (:276) separa só em `"\n"`, a quebra que o git emite; FF, U+2028 e U+0085 seguem dentro da linha, e a `MARCA_DO_CONSERTO` (sem âncora) acha a marca em qualquer posição da linha. CRLF de arquivo deixa `\r` no fim da linha, sem efeito na busca nem no `+++ b/` (nome com CR vem citado pelo git e já recusa).
- O teste `test_marca_depois_de_cr_ff_ou_separador_unicode_na_mesma_linha_recusa` cobre os quatro separadores da S2 por `subTest`, com comportamento (o portão recusa a marca sem cartão), não leitura da fonte.

## Achados
- A1 (bloqueante) tests/mutantes/v048-erros-p2-6.json:66 · os ids M42 (:66) e M43 (:76) repetem os da v048-erros-p2-4.json (:36 e :46); o `forge-mutante` recusa o conjunto das specs do pedido e nada executa. Renumerar os dois da -6 para M47 e M48. Mesmo defeito do A1 do QA, confirmado pela S1.

## Sondas
- S1 · `bin/forge-mutante --processos 1 tests/mutantes/v048-erros-p2-4.json tests/mutantes/v048-erros-p2-6.json` · espera: as duas specs executam · obtido: `spec inválida; nada foi executado.` e `id de mutante repetido entre as specs: M42, M43`

## Parecer
Reprovado. O código do delta fecha a S2 com teste de comportamento e fica em 150 linhas, no teto; falta renumerar os dois mutantes da spec -6 (A1), sem mudar código nem teste.
