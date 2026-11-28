---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v0479-vermelho-evals
commit: 7fd41020633bfa995c38bfa969f8c1dce5993d3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 E14.15 (delta da volta 1 do #970, VERMELHO-TESTS-EVALS)

Revalidação. Rodada anterior: reprovado em `05ee6676` (v048 E13.40), pelo A1. Li o delta com `forge-check parecer delta docs/reviews/v0479-vermelho-evals.md`: intervalo `05ee66764cc0..7fd41020633b`, e no domínio só `tests/mutantes/forge-testes-modulos-nome.json` (commit `7fd41020`). Os outros dois commits do intervalo (`879f2378`, `b9c01e56`) são pareceres.

## Parecer
Aprovado. O A1 da rodada anterior está resolvido.

- No M1 e no M2, o `de` agora é a l. 1287 atual de `bin/forge-testes`, `modulos_pedidos = [nome_do_modulo(m) or m.removeprefix("tests.") for m in args.modulos.split(",")]`. Os dois `para` trocam só o corte, como antes: o M1 tira o `removeprefix` e o M2 troca o corte por `replace`. A guarda e o teste de cada um não mudaram. Nenhum mutante saiu da spec (M1 a M3).
- `bin/forge-mutante --processos 1 tests/mutantes/forge-testes-modulos-nome.json` no `7fd41020633b`: M1, M2 e M3 morreram. O M1 morre porque `tests.test_outro` passa a ser recusado (rc 2 onde o teste espera o plano). O M2 morre porque `tests.tests.test_outro` passa a ser aceito (o teste espera rc 2).
- Testes que o diff toca, com ambiente limpo e `python3 -I`: `ConferirTodas` de `tests/test_forge_mutante.py` deu `Ran 5 tests ... OK`. A classe `Vermelho` de `tests/test_testes_tocados.py` deu `Ran 48 tests ... OK`.
- ci: 7fd41020633bfa995c38bfa969f8c1dce5993d3c verde
- Run 46173441792: `suíte (python 3.12, partes 1/5 a 5/5)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, `teto de pulados`, `instalação`, `árvore já provada na develop` e `catraca (conferência)` passaram. Ficam de fora só `bateria (pareceres)` e `bateria`, que esperam os pareceres. O `ConferirTodas` que reprovou a parte 4/5 no `05ee6676` agora passa.

O A1 recomendado da rodada de 20/11 (o `rglob` em `nome_do_modulo` sem conferir `__init__.py`) segue como cartão depois do merge.
