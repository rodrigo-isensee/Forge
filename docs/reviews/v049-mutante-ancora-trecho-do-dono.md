---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-ancora-trecho-do-dono
commit: 5cba56a2a74cfab74dae4848fdcb410e0a96f378
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1135, PR 1356, MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE, trecho do dono)

- ci: 5cba56a2a74cfab74dae4848fdcb410e0a96f378 verde

## Achados
- A1 (bloqueante) bin/forge-mutante:1019 · aplicar_trecho cria pastas e grava copia/arquivo antes do git apply validar o caminho; caminho absoluto no patch escreve fora da pasta temporária (S1, S2), contra a docstring da 1007. Recuse absoluto e `..` antes de gravar, com teste do ramo.

## Sondas
- S1 · patch `diff --git a/<S>/escrito.py` absoluto, com `<cwd>/<S>/escrito.py` na árvore, `--conferir --todas --trecho` · espera: rc 2 e nada gravado fora do tmp · obtido: rc 2 e `<S>/escrito.py` criado com o conteúdo do repositório (sobrescreve se existir)
- S2 · patch com caminho `../../fora/sub/x.py` (e absoluto `<S>/absfora/y.py`), `--conferir --todas --trecho` · espera: rc 2 sem efeito fora do tmp · obtido: rc 2 e as pastas `<S>/fora/sub` e `<S>/absfora` criadas

## Parecer
Reprovado no head 5cba56a2 por A1 (escrita fora da pasta temporária; o brief pede conferir "caminho fora"). O resto confere:

- Comportamento: o trecho aplica numa pasta com `git init` própria; rc 1 para âncora que some (os três modos), rc 2 para trecho que não aplica, vazio ou ausente (o `ValueError`/`OSError` cai no `except` do `conferir`, saída 2 e stdout vazio; nunca vira aprovação). Apagado ou link no lugar conta como ausente (`alvo_seguro`). A árvore de trabalho não muda pelo caminho normal (o patch só toca a cópia); com A1, muda por caminho absoluto.
- Desvio do módulo novo para a classe `ConferirTrechoDoDono` de `tests/test_forge_mutante.py`: justo, o mapa do `forge-testes` era proibido e o módulo já é mapeado.
- Mutante realinhado de `tests/mutantes/v047-specs-conferidas.json` (guarda da linha 1122): a nova âncora `if todas or spec in do_trecho` segue a mesma guarda (`--todas` não confere `linha_base`); sem `--trecho`, `do_trecho` é vazio e o mutante `False or ...` volta a conferir as isentas. Rodei esse mutante: morreu (`bin/forge-mutante:1122`). Não afrouxa regra: o `{**dados, "isentas": []} if todas else dados` antigo equivale ao novo com `dados.get("isentas", [])`.
- Tamanho: +67 -5 em `bin/forge-mutante`, dentro do H1; um comportamento.
- Testes: os 9 de `ConferirTrechoDoDono` passaram um a um (`FORGE_SUITE_PROCS=1`); `--conferir --base 7f062093 --rev HEAD` saiu 0. As duas specs `tests/mutantes/v049-mutante-ancora-trecho-do-dono*.json` declaram um mutante por guarda nova.
- Correção sugerida: em `aplicar_trecho`, antes do `mkdir`, recusar (ValueError, saída 2) o caminho absoluto ou com parte `..` (ou ler com `ler` antes e criar só dentro de `copia` conferido por `resolve()`), com teste do ramo de falha que afirma rc 2 e nenhum arquivo fora do `TMPDIR`, e mutante declarado da guarda.
