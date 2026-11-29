---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (linha de achado fora da checagem de escrita do brief; E14.359, volta 1)

Volta 1 por delta (G1.2) no head 396fbdcd (PR #1007). A rodada anterior (head 0fad105f, reprovada por A1) fica no git.

## Gatilhos
Gatilhos: controle do Forge (barreira de escrita do `forge-check brief`, VV-3), `bin/forge-check`.

## Delta lido
- `forge-check parecer delta` dá `0fad105f..396fbdcd`, e no domínio só `bin/forge-check` mudou, em três trechos.
- `bin/forge-check:4385`: `ACHADO_NO_ENTREGAR` passa a ser só o texto do padrão. O padrão é o mesmo, byte a byte: âncoras `^` e `$`, os quatro tipos, `[0-9a-f]{7}` e `A\d+`.
- `bin/forge-check:9298`: `re.match(ACHADO_NO_ENTREGAR, linha)` tem a mesma semântica de `compiled.match`: ancora no início e usa as mesmas flags (nenhuma). A condição `(tipo, id, texto) in conferidos` não mudou. A exceção continua sem abrir escrita real: só igualdade exata com o achado relido do parecer do mesmo pedido, sem problema, na ref. Não há outro uso da constante (`grep` em `bin/`, `tests/`, `hooks/` e `scripts/`).
- `bin/forge-check:5072`: só a docstring mudou.
- Os testes não mudaram no delta, e `MEDIDA_DO_CORPUS` também não (o teto não foi mexido).

## Revalidação
- A1 (bloqueante, CI vermelho por custo no corpus dos hooks): fechado. `test_corpus_nos_dois_hooks` passou no clone de revisão, e o job `suíte (python 3.12, parte 4/5)` do run 46256148318 passou no head 396fbdcd.
- Abuso: `tests.test_brief_sonda_escrita` teve 13 testes OK no head. `forge-mutante tests/mutantes/v048-brief-achado-escrita.json` no 396fbdcdaed3 matou M1 a M6.

## Parecer
- ci: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o delta do `forge-check parecer delta`, o módulo de abuso, o teste do corpus e o `forge-mutante`. O delta não traz credencial, dependência nem workflow, então não precisei de ferramenta externa.
