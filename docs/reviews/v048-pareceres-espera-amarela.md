---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: d08b96aa8d57ad4eecca2c414ce5efd441a0396f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.561, revalidação da volta 1)

Revisado só o delta: `forge-check parecer delta docs/reviews/v048-pareceres-espera-amarela.md`, intervalo `3d77cc5cef8668d23c86444efb9dcb363b1cf6c9..d08b96aa8d57ad4eecca2c414ce5efd441a0396f`, no domínio: tests/catraca.py, tests/mutantes/v048-pareceres-espera-amarela.json, tests/mutantes/v048-pareceres-espera-amarela-2.json, tests/test_catraca.py, tests/test_reval_delta.py.

- ci: d08b96aa8d57ad4eecca2c414ce5efd441a0396f verde

## Parecer
Aprovado. O A1 da 1ª rodada está resolvido: o CI do Revisar-sha (run 46305296886) passou nas 5 partes da suíte, e `tests.test_reval_delta.Guarda` passa localmente.

Conferido no delta:
- Lista da guarda (`_NOME` em tests/test_reval_delta.py): `tests/test_catraca.py` passa de 1 para 2 com comentário que diz o motivo. Faz sentido: as duas citações de `README.md` (linhas 4347 e 4938) são dados sintéticos de teste, sem efeito normativo. O comentário da lista pede também o parecer de segurança, que é do security-engineer.
- `volta_do_autor` (tests/catraca.py:2162-2166): o `git diff --name-only -z <commit> <head>` só restringe, por um `and` no `any()`. Por isso não abre espera para o reprovado do head: com o `commit:` igual ao head, o `log` sai vazio antes do diff. O diff que falha devolve False, ou seja, é defeito (rc 1). A docstring descreve o comportamento novo. São cerca de 6 linhas de código, um comportamento só, dentro do teto H1.
- Testes novos: o par commit e revert sai 1 e não mostra "catraca: espera" (sonda S1 da segurança); o revert seguido de outra mudança fora dos livres sai 3; o `git` falso, que devolve 128 só no `diff`, prova o ramo de falha, e o mesmo teste afirma antes o True com o git real. O teste reforçado `test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3` agora falha na base: com tests/catraca.py da dd5bbbeb sai "1 != 3".
- Mutantes: E5 e E6 realinhados à linha nova, E8 (o `if cod` do diff) e E9 (sem o `n in mudados`, na spec -2) morreram em d08b96aa8d57, com 1 processo. `forge-mutante --cobertura --base 3d77cc5c`: as linhas 2163 e 2166 estão cobertas. Testes afetados: `tests.test_catraca.EsperaNaoEVermelho` e `tests.test_reval_delta.Guarda` (43 testes, OK).
