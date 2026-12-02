---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hookspath-so-leitura
commit: a915648ea0ac07f98ac918818fc4083936a2a4ee
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 hookspath só leitura (E14.1294, PR 1129)

- ci: a915648ea0ac07f98ac918818fc4083936a2a4ee verde

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Abuso `--global` | `test_escrita_global_recusa` | escrita global do caminho dos hooks | passou |
| Abuso `--file`, `-f`, `--file=` | `test_escrita_por_arquivo_recusa` | escrita por arquivo | passou |
| Abuso `-c`, também antes de `config --get` | `test_escrita_por_c_recusa_tambem_antes_de_uma_leitura` | `-c` não vira leitura | passou |
| Abuso `--unset`, `unset`, `--unset-a` (abreviada), `-le` (agrupada) e misturas com `--get`, `--list`, `--add` | `test_unset_recusa_tambem_junto_de_uma_leitura` | ação a mais junto da leitura | passou |
| Abuso edição `-e` com `--get` | `test_edicao_curta_recusa_junto_de_uma_leitura` | opção curta | passou |
| Controles de leitura (`--get`, `--get-all`, `--global --get`, `--show-origin`, `--file ... --get`, `--list`, `-l`) e de ativação (`core.hooksPath .githooks`) | `test_leitura_passa` | leitura passa; ativação mantida | passou |

## Cenários e resultado real
- Teste do PR: `python3 -m unittest tests.test_hookspath_so_leitura` · Ran 6 tests · OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_hookspath_so_leitura`): `vermelho: base=89858b879559 head=a915648ea0ac`; `test_leitura_passa` H=ok B=falha · prova (asserção); os 5 de abuso passam na base (esperado: guardam a recusa que já existia, e quem os prova é a mutação). `contagem: não prova (passa na base)=5; prova (asserção)=1`.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-hookspath-so-leitura.json`, rev=a915648ea0ac): M1 morreu (conformidade.py:3148), M2 morreu (1597), M3 morreu (1598), M4 morreu (3146), M5 morreu (1596), M6 morreu (1596). Nenhum sobrevivente. `--cobertura --base origin/develop`: todas as linhas de guarda mudadas (1596, 1597, 3146, 3148) têm mutante declarado.
- Sondas fora do teste (hook rodado direto): recusados (saída 2) `get && --global escrita`, `get; escrita`, `--replace-all` com `--get`, `--list --edit`, `$(escrita)` dentro de um `--get`, `--get --type --add`, `--get --get-all`, `--get ... --global --unset`; passam (0) só leituras (`--get-regexp --system`, `--get ... -f x -z`, `--get ... | cat`) e `config <nome> <valor> --get` (o git lê, é padrão de valor, não escrita). Sem furo achado.
- CI: `gh pr checks 1129` no head a915648ea0ac, todos os checks concluídos e verdes (suíte 1 a 10, bateria, catraca, instalação, teto de pulados); nenhum pendente; suíte inteira não rerrodada.
- Observação sem achado: a forma nova `git config get core.hooksPath` (subcomando, sem opção) segue recusada; erra para o lado seguro.
