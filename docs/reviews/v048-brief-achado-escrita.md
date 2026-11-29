---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.357, PR 1007, volta 1 no head 396fbdcd)

- ci: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c verde

## Delta lido
`forge-check parecer delta docs/reviews/v048-brief-achado-escrita.md` (revalida: sim), de 0fad105f a 396fbdcd: só `bin/forge-check` (8 linhas: 4385, 5072-5074, 9298); o resto do delta são os pareceres de QA e segurança.

## Parecer
Aprovado. A1 resolvido: `ACHADO_NO_ENTREGAR` virou texto e `sem_texto_de_achado` usa `re.match` na chamada, sem `re.compile` na carga do módulo; `tests/apoio_volta_unica.py` e `tests/provas/` sem mudança desde a base, então o custo voltou ao teto sem mexer na medida. `test_corpus_nos_dois_hooks` passa no CI (run 46256148318, `suíte (python 3.12, parte 4/5)` verde no head) e local (S1 refeita: OK, com `tests.test_brief_sonda_escrita`, 14 testes OK). A2 resolvido: a docstring de `achados_do_pedido` diz que o sha é o `commit` do parecer, de `marca_do_achado` (`bin/forge-check:4727`), e que ele não entra na comparação. A3 segue recomendado, cartão se aparecer caso real. A guarda não mudou (mesmo padrão, mesma condição): os mutantes M1 a M6 da 1ª rodada valem. Toca `bin/forge-check`: o merge pede o rótulo do dono.
