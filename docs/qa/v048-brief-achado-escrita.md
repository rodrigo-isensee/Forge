---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-brief-achado-escrita (E14.358, PR 1007, volta 1, delta 0fad105f..396fbdcd)

- ci: 396fbdcdaed322b21b5a0c10a5c8a303bf76b45c verde

CI do head 396fbdcd (run 46256148318, `gh pr checks 1007`): suíte 3.12 partes 1 a 5 (a 4/5, que caía, agora passa: 8m16s), bateria 3.14, verificações longas, instalação, passos, pareceres e árvore já provada: pass.

## Delta lido
`396fbdcd` toca só `bin/forge-check` (4+/4-): `ACHADO_NO_ENTREGAR` vira texto, `re.match(ACHADO_NO_ENTREGAR, linha)` roda dentro de `sem_texto_de_achado` (e na função que lê a linha do brief), sem `re.compile` no carregamento; docstring de `achados_do_pedido` corrigida (o sha é o `commit` do parecer). Teto do corpus intocado. A obrigação (BRIEF-ACHADO-ESCRITA-FALSA) e a tabela critério → teste da 1.ª rodada seguem valendo; o delta não muda comportamento.

## Resultado
- `python3 -m unittest tests.test_brief_sonda_escrita`: 13 testes, OK.
- A1 da rodada anterior (corpus acima do teto) resolvido: parte 4/5 do CI verde no head.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-brief-achado-escrita.json --base 0fad105f697e95bc8f21ea39cd7c8098ffdd9204`:
```
base=0fad105f697e95bc8f21ea39cd7c8098ffdd9204 mb=0fad105f697e95bc8f21ea39cd7c8098ffdd9204 rev=396fbdcdaed322b21b5a0c10a5c8a303bf76b45c
M1 · morreu · bin/forge-check:9299
M2 · morreu · bin/forge-check:9299
M3 · morreu · bin/forge-check:9306
M4 · morreu · bin/forge-check:5068
M5 · morreu · bin/forge-check:5076
M6 · morreu · bin/forge-check:5076
```
Os 6 morreram. O vermelho da 1.ª rodada (teste novo falha na base) não muda: o delta não adiciona teste.
