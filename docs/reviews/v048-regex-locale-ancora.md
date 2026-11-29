---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-regex-locale-ancora
commit: 8940576938644108ae19af31ea8dde19a5716633
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (melhoria/v048-regex-locale-ancora, #980, E14.83)

1.ª rodada completa no head 89405769 (base 8c29c299), cartão REGEX-LOCALE-ANCORA (E14.75, A1 recomendado do review do #949). Diff: 4 arquivos, +57 −3; um commit, `fix(testes)`, mensagem clara.

## O que foi lido
- `tests/apoio_locale.py:10`: `AVISO_DE_LOCALE` agora exige `^\S+: line N: warning: setlocale: LC_X: cannot change locale (`, com `re.M`. Antes, `^.*: line \d+: warning: setlocale: .*` casava uma linha do hook que trouxesse o aviso no meio. Faz o que o cartão pede, nem mais nem menos.
- Arquivo de apoio fora da lista do brief: necessário. `bin/forge-mutante:142` (`TESTE`) recusa mutar `tests/test_*.py` ("arquivo de teste não se muta", linha 491); com a expressão no `test_pre_push_trava.py`, nenhum mutante poderia provar a âncora. O módulo é importado só por `tests/test_pre_push_trava.py:19` e o uso real segue em `:630`.
- `tests/test_pre_push_trava.py:84-99`: 3 testes de comportamento (tira o aviso inteiro, inclusive no formato `bash: line 1:`; mantém a linha que imita o aviso no meio; mantém a linha sem `LC_X: cannot change locale (`). Nenhum lê o texto da fonte.
- Guardas do diff: a única linha mudada é a expressão, com 2 mutantes declarados em `tests/mutantes/v048-regex-locale-ancora.json` (âncora `\S+` e formato inteiro), cada um ligado ao teste do ramo que ele quebra.
- `import re` segue usado em `test_pre_push_trava.py:890`.
- Tamanho (H1): 1 linha de código (a expressão), movida para o módulo de apoio e trocada; dentro do teto.
- Fragmento `changelog.d/v048-regex-locale-ancora.md` presente.

## Verificações
- Testes do diff, à mão no head: `python3 -m unittest tests.test_pre_push_trava.AvisoDeLocale -v` · Ran 3 tests, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-regex-locale-ancora.json` · RLA-M1 morreu, RLA-M2 morreu (rc=0).
- `bin/forge-mutante --cobertura --base 8c29c29930bd5f33f9d9435793366de8cfdac058` · `base=8c29c299… rev=89405769…`, sem guarda descoberta.
- ci: 8940576938644108ae19af31ea8dde19a5716633 verde
- CI do head (run 46187979092): suíte partes 1 a 5 em 3.12, teto de pulados, bateria (passos, verificações longas, python 3.14), instalação, árvore já provada e catraca (conferência) verdes.

## Parecer
Aprovado. A expressão casa só o formato do aviso do bash, os mutantes morrem pelos testes declarados e o arquivo de apoio a mais é o que torna a guarda mutável.
