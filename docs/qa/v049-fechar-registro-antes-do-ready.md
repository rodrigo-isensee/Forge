---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-registro-antes-do-ready
commit: 44160e30bc3b53fa48b8e9933a783f4f35b186ea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 FECHAR-REGISTRO-ANTES-DO-READY (E1.2434, PR 1541)

- ci: 44160e30bc3b53fa48b8e9933a783f4f35b186ea verde
Todos os checks do head concluídos e verdes (`gh pr checks 1541`), fora `bateria (espera parecer)`, que espera este parecer. Inclui `mutação (specs do diff) (tests/mutantes/v049-fechar-diz-pronto.json)` pass e as 10 partes da suíte.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FECHAR-REGISTRO-ANTES-DO-READY (a linha `registro: o rascunho #N vira pronto` sai antes do `gh pr ready`) | `tests.test_fechar_rascunho.RascunhoDaEntrega.test_registro_do_pronto_sai_antes_do_gh_pr_ready` | ordem na mesma saída; marca do `gh pr ready` exatamente 1 vez e registro exatamente 1 vez (não passa vazio nem duplicado) | passou |
| Mutante M3 (inverte a ordem) | o mesmo teste | n/a | morto |

## Cenários e resultado real
- Diff: só teste, spec de mutantes e fragmento de changelog; `bin/forge-fechar` não muda (o registro já saía antes do `gh pr ready`, linha 2751). Vermelho contra a base não se aplica (comportamento já existente); a prova de vermelho é o M3.
- `python3 -m unittest tests.test_fechar_rascunho`: 5 testes, OK.
- M3 à mão (troca `de`/`para` da spec aplicada numa cópia, só o teste novo): `FAILED (failures=1)`; `bin/forge-fechar` restaurado (`git checkout`), árvore limpa.
- `bin/forge-mutante` local não rodou: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75". Carga alta: vale o job do CI (`mutação (specs do diff)`, pass, run 49666922108), como o brief manda; o log do job não foi legível daqui (host do blob fora da rede liberada), vale o status pass.
- Janela de carga: `cpu.pressure` não existe no cgroup; `cpu.stat` lido, usage_usec 321171801276 (acumulado, throttling não analisado); a prova decisiva é o CI, e a rodada local foi curta (testes de ~2 s).
- Mutantes vs. diff: nenhuma linha de guarda de `bin/` mudou; M3 cobre o requisito novo.
