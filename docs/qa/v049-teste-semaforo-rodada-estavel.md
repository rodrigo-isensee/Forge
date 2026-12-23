---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-rodada-estavel
commit: dbf6d83db0b1d33a67b1cc724ea418f25cd58412
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049-teste-semaforo-rodada-estavel (E1.3511, PR 1686)

- ci: dbf6d83db0b1d33a67b1cc724ea418f25cd58412 verde

Diff 1976c763..dbf6d83d: só `tests/test_semaforo_rodada.py` e o fragmento do changelog; `hooks/pesado.py` não muda.

**Afrouxamento real: não.** Nenhuma asserção saiu e os limites de 3 s ficam; entraram duas asserções sobre o dono da vez. O `rodada filho` passa a ter pid de sessão diferente do dono da trava, então só a guarda de ancestral o dispensa da espera (antes, a mesma sessão também o dispensava).

## Achados

## Critério → teste → resultado
Sem especificação de UX: os critérios são os do brief e do cartão TESTES-INSTAVEIS-QUE-PARAM-ENTREGA (fatia da vez do semáforo). `test_x` abaixo é `test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com `t1` na pasta temporária, a base cai e o head passa | `test_x`, `TMPDIR` terminado em `t1` | `t1` no `cwd` | passou |
| Guarda de ancestral desligada, o head cai | `test_x` numa cópia de rascunho | espera pela própria vez | passou (cai) |
| O head passa 10 vezes seguidas | `test_x`, 10 rodadas | n/a | passou: 10 de 10 |
| Os demais testes do módulo seguem verdes | `tests.test_semaforo_rodada` | n/a | passou: 14 com H=ok |

## Cenários e resultado real
Cópias por `git archive` da base e do head, em rascunho; comando: `python3 -m unittest` só com o `test_x`.

| Cópia | Pasta temporária | Resultado |
|---|---|---|
| base | com `t1` | `FAILED`, `0.00037 not greater than or equal to 3` (o controle "outro") |
| head | com `t1` | `OK`, 5,7 s |
| base | sem `t1` | `OK`, 4,6 s |
| base, guarda desligada | sem `t1` | `FAILED` no controle "outro" (0,07 s), efeito indireto |
| head, guarda desligada | sem `t1` | `FAILED`, `4.087 not less than 3 : esperou a própria vez` |

A guarda desligada é a de `hooks/pesado.py` (`if RODADA and ... e_ancestral(...)` em `principal`), a mesma que `tests/mutantes/v048-semaforo-agentes.json` declara para o `test_x`. No head, o teste a acusa na asserção dela; na base, só caía depois, no controle.

**10 rodadas no head:** 10 `OK`, de 4,49 s a 4,71 s, sem `t1` na pasta.

**Vermelho antes do verde.** A mudança é só de teste, então `--vermelho` não tem o que reverter além do changelog; o vermelho que vale é a linha "base, com `t1`" acima. Saída de `forge-testes --vermelho 1976c763dbc9ee43b576876c1aa67b26d39461fc --modulos test_semaforo_rodada`:

```
vermelho: base=1976c763dbc9 head=dbf6d83db0b1 módulos=test_semaforo_rodada (restrito por --modulos)
revertidos à base: changelog.d/v049-teste-semaforo-rodada-estavel.md
mantidos no HEAD: tests/test_semaforo_rodada.py
contagem: não prova (passa na base)=14
nenhum teste prova a mudança.
```

**Mutantes.** O diff não muda linha de guarda, e o pedido é só de teste; não declarei mutante novo nem rodei `bin/forge-mutante`.

**CI.** `gh pr checks 1686` no `dbf6d83d`: suíte 1 a 10 de 10, instalação, catraca, mutação, teto de pulados e pareceres verdes; só `bateria (espera parecer)` pendente.
