---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: cb75327556c36135066cf1e8b475678fbe3ce2e8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, E1.3482 (PR 1678, `--conferir --base` confere as specs do arquivo tocado)

Aprovado. A1 e A2 atendidos: as duas specs rodaram no CI do head e todos os mutantes delas morreram, o AT7 inclusive. Nenhum achado novo no delta.

Há afrouxamento real: **não**. No delta, as duas specs só mudam o texto de `guarda` (`de`, `para` e `testes` iguais), o teste só ganha asserção e `bin/forge-mutante` só muda docstring.

- ci: cb75327556c36135066cf1e8b475678fbe3ce2e8 verde
  `gh pr checks 1678` antes deste parecer: tudo concluído e verde (há jobs de push na develop pulados), fora `bateria (espera parecer)`, pendente.

## Revalidação
Delta de `forge-check parecer delta`: `f883757d..cb753275`, com `bin/forge-mutante`, `tests/test_forge_mutante.py` e as specs `v049-mutante-arvore` e `v049-mutante-ancora-trecho-do-dono-2`.

| Item da rodada anterior | Situação no head |
|---|---|
| A1, `v049-mutante-arvore` sem rodada no CI | atendido: job 158803071221, 8 de 8 mortos |
| A2, `v049-mutante-ancora-trecho-do-dono-2` sem rodada no CI | atendido: job 158803071370, 6 de 6 mortos |
| AT7, vivo no CI do 9281cb88 (decisão técnica do pedido, 23/12 14:11) | morre no head |

CI do head, sobre o merge de teste `bf8a4969` (cb753275 + develop `bdc2e194`). Linhas do log, job 158803071221:
```
forge-mutante: pedido=v049-mutante-arvore rev=bf8a4969f251 spec=0e500f1f77f66f70c916054b8c3bd67e85ad4448638ed9502f7cd26dab594173
AT1 · morreu · bin/forge-mutante:1121
AT2 · morreu · bin/forge-mutante:1126
AT3 · morreu · bin/forge-mutante:1302
AT4 · morreu · bin/forge-mutante:1308
AT5 · morreu · bin/forge-mutante:1338
AT6 · morreu · bin/forge-mutante:1966
AT7 · morreu · bin/forge-mutante:1381
AT8 · morreu · bin/forge-mutante:1384
```
Job 158803071370:
```
forge-mutante: pedido=v049-mutante-ancora-trecho-do-dono-2 rev=bf8a4969f251 spec=53eb39e2e6844b4a9e7b84b102eb7781708a86f2f9fd8f0f747b94e1de40f817
M9 · morreu · bin/forge-mutante:1291
M10 · morreu · bin/forge-mutante:1389
M11 · morreu · bin/forge-mutante:1254
M12 · morreu · bin/forge-mutante:1256
M13 · morreu · bin/forge-mutante:1248
M14 · morreu · bin/forge-mutante:1248
```

As outras quatro specs rodaram de novo no mesmo merge de teste, 8 de 8 mortos em cada, sem sobrevivente nem "sem veredito":

| Spec | Job |
|---|---|
| `tests/mutantes/v047-specs-conferidas.json` | 158803071128 |
| `tests/mutantes/v049-conferir-spec-do-arquivo-2.json` | 158803071244 |
| `tests/mutantes/v049-conferir-spec-do-arquivo.json` | 158803071329 |
| `tests/mutantes/v049-mutante-ancora-trecho-do-dono.json` | 158803071207 |

A asserção nova (`--base HEAD` sem `--rev`, só a spec nova na árvore, saída 1 com o nome dela) é a que mata o AT7: a prova dela é o mutante.

`bin/forge-testes --vermelho 4a1ecb57dcc7cbfe71212c769d666bd457d1c10c --modulos test_forge_mutante` no head, saída 0, última linha:
```
contagem: não prova (passa na base)=232; prova (asserção)=5
```

Estáticos no head, base `4a1ecb57`: `--cobertura` lista como cobertas as linhas 1315, 1316, 1317, 1319, 1327, 1386, 1405 e 1411; `--conferir --rev HEAD` achou o trecho de cada spec do diff no lugar.

A tabela critério → teste da rodada completa (commit `df013a7c`) segue valendo: o delta não muda comportamento.
