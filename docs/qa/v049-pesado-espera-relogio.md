---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: e22da1dc2fae24d38e02232f899855df1af715d4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049-pesado-espera-relogio (E1.58, PR 1162, revalidação do delta da volta E1.32)

- ci: pendente no momento da leitura (head e22da1dc2fae24d38e02232f899855df1af715d4: `bateria (pareceres)` e `árvore já provada na develop` verdes; instalação, bateria (passos), suíte e `catraca (conferência)` em andamento ou na fila). A linha `- ci: <sha40> verde` entra quando o `gh pr checks 1162` fechar verde; o aprovado vale só com ela (PQ-3).
- suíte: e22da1dc2fae24d38e02232f899855df1af715d4 rc=0 módulos=test_hooks_pesado (17 testes, `bin/forge-testes tests/test_hooks_pesado.py`; suíte inteira não rodada, ordem do dono)

Delta lido por `forge-check parecer delta` (2fdbab2c..e22da1dc): `hooks/pesado.py`, `tests/test_hooks_pesado.py`, três specs de mutantes. A1 e A2 do parecer anterior estão fechados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `+o`, `+O`, `+e`, `-eo`, `-euo`, `-C`, `-c --`, `-c -e`, `-oO`, `--rcfile` antes do `-c` pesam; `python3 --check-hash-based-pycs` pesa (S1 a S7) | `test_casca_com_opcao_mais_ou_junta_antes_do_c_pesa` | `+`, opção junta, caixa original, `--`, longa com argumento | ok (A1 fechado) |
| Sem texto do `-c`, a casca segue leve | `test_casca_sem_texto_do_c_segue_leve` (`+c`, `-e`, `-C` sem `-c`, `--`, `-c --`, `-c -e` no fim) | texto ausente | ok |
| Casos leves seguem leves | `test_o_legitimo_segue_leve` e os de cima | script em vez de `-c` | ok |
| Specs numa só rodada (A2) | ids M1 a M18 únicos | ids repetidos | ok |

Sondas extras minhas, `pesado.pesado(cmd, PESADOS_DO_FORGE)`: pesam `bash -lc`, `sh -eu -c`, `sudo bash +o posix -c`, `bash -co pipefail "…"`, `bash --init-file /dev/null -c`, `bash +eu -c`, `env FOO=1 bash -C -c`, `bash -x -v -c`, `bash -O extglob +O nullglob -c`, `BASH -c`, `python3 -W error -X dev …`; seguem leves `bash -C x.sh`, `bash +e script.sh`, `bash -o pipefail run.sh`, `bash --norc run.sh`, `bash -c "echo oi"`, `bash +o posix -c "echo oi"`, `bash -c --`, `bash -- run.sh`, `echo bash -c bin/forge-mutante`. Nenhuma divergência.

## Mutantes (carga 3,64 na hora, abaixo de 8; as duas specs numa rodada)
`bin/forge-mutante tests/mutantes/v049-pesado-espera-relogio.json tests/mutantes/v049-pesado-espera-relogio-2.json`: rc=0, M1 a M18 morreram (linhas 337, 341-343, 346-349, 363 e 366 de `texto_do_c` e `inicios_sem_lancador` cobertas; 52, 86, 523 e 534 do resto). Lista conferida contra o diff: toda condição mudada tem mutante.
Vermelho antes do verde: não rodado (máquina pesada, ordem do dono); os mutantes mortos provam que os testes novos caem sem o código.

## Corpo do PR
O corpo ainda não traz os ataques desta volta: não bloqueia o QA (fora do domínio do parecer); o review o confere.
