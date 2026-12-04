---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: ee59089ec647ec5ca15f3096425388c8fd74b207
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049-mutante-arvore (PR 1177, E1.178)

Review de código, 1.ª rodada, da entrega E1.169 (cartão I-074) no head ee59089e, base 829e6f41. A instância é outra, não a do autor. Diff: `bin/forge-mutante` (55 linhas a mais, 18 a menos, abaixo do teto H1), `tests/test_forge_mutante.py` (7 testes), `tests/mutantes/v049-mutante-arvore.json` e `-2.json` (AT1 a AT10), o T4 de `tests/mutantes/v047-specs-conferidas.json` realinhado (E1.177) e `changelog.d/v049-mutante-arvore.md`.

- ci: ee59089ec647ec5ca15f3096425388c8fd74b207 verde
- ci, detalhe: `gh pr checks 1177` rc 0; runs 47288774930 e 47288774934 com `headSha` ee59089e e `success`: as 10 partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, `catraca (conferência)` e `bateria (suíte verde, falta parecer)` em `pass`
- testes do diff: `python3 -m unittest tests.test_forge_mutante.ConferirTodas tests.test_forge_mutante.Conferir`, 19 testes OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-mutante-arvore.json tests/mutantes/v049-mutante-arvore-2.json --base 829e6f41` rc 0, AT1 a AT10 morreram; `--cobertura --base 829e6f41` rc 0, cada guarda mudada coberta (carga abaixo de 8 conferida antes, numa chamada separada)

## Os quatro ataques, o aviso e o --rev HEAD
Conferidos nos testes e com sondas minhas num repositório temporário, com o `bin/forge-mutante` do head:
1. Árvore suja com um trecho que o HEAD não tem: sem `--rev`, a spec corrigida e ainda sem commit confere (rc 0), e o trecho que saiu só da árvore dá `aparece 0 vezes` (rc 1). No `--base`, a spec nova não versionada entra. Sonda minha, rodada de uma subpasta: a spec nova com o trecho errado sai rc 1 nos dois modos (o `chdir` para a raiz vale também no caminho da árvore).
2. Arquivo apagado: o vigiado conta como ausente (rc 1); a spec versionada apagada sai da lista (`lexists`). Sonda: spec no índice e apagada do disco dá rc 0 no `--base` (fora da lista) e rc 2 `nenhuma spec ... da árvore de trabalho` no `--todas`, sem traceback.
3. Link simbólico para fora: a leitura passa pelo `alvo_seguro` da execução, que não segue link e recusa o que fica fora da raiz ou não é arquivo. O `arquivo` com `..` já cai antes, no `validar_spec` (sonda: rc 2, `spec inválida`).
4. HEAD de propósito: `--rev HEAD` literal lê o commit, sem aviso (rc 1 e stderr vazio nos testes). Só a falta do `--rev` escolhe a árvore. A execução e a `--cobertura` seguem no HEAD (AT10).
- Aviso: sai só com a árvore lida e suja, nomeia o commit e ensina o `--rev HEAD` (AT9). Árvore limpa: nada de aviso e o mesmo resultado de antes, que é o caso do CI.

## Achados
- A1 (recomendado) bin/forge-abrir-pr:58 · chama `--conferir --base` sem `--rev`: com a árvore suja, agora confere a árvore, não o commit que vai no PR. O CI ainda pega, e o brief vedou o arquivo. Cartão: passar `--rev HEAD` ali e corrigir o "no HEAD" do docstring em scripts/varredura-divida.py:67.

## Sondas

## Parecer
Aprovado. Faz o que o cartão I-074 pede, nem mais nem menos. Sem `--rev`, o `--conferir` lê a árvore de trabalho e avisa quando ela está suja; com `--rev`, lê o commit, como antes. Com a árvore limpa, o resultado não muda. A leitura nova reusa o `alvo_seguro` em vez de criar outra guarda de caminho, e o `ler(None, ...)` deixa o resto da conferência igual (a `linha_base` das isentas segue no merge-base). Cada guarda mudada tem um mutante, morto por um teste de comportamento do ramo de falha. O autor já apontou o risco do A1 no PR: ele não bloqueia, porque o portão é o CI, que roda com a árvore limpa.
