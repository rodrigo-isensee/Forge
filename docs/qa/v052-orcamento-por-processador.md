---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-orcamento-por-processador
commit: 3db4dcce0822124b3086b75567579cbf120c294b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 orçamento de 1 MB por tempo de processador (E900.1374, PR 2040)

- ci: 3db4dcce0822124b3086b75567579cbf120c294b verde

CI lido por `gh pr checks 2040`: as dez partes da suíte, `bateria (suíte verde, falta parecer)` e `mutação (specs do diff)` concluídas e verdes. Pendentes só as que esperam o parecer.

Diff: `tests/test_decisao_a_mao_recusada.py`, a spec de mutantes e o fragmento de changelog. Nenhum código de produção mudou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Passa com a máquina carregada | `test_orcamento_de_um_mega` | 1 MB, 0,5 s | passou |
| Espera não reprova | `test_orcamento_nao_conta_a_espera` | 0,6 s parado em cada uma das 4 leituras | passou |
| Leitura quadrática reprova | `test_orcamento_reprova_a_leitura_quadratica` e a spec em `tests/mutantes/v052-orcamento-por-processador.json` (CI) | custo quadrático | passou; o check de mutação do diff saiu verde |

## Cenários e resultado real
- `python3 -m unittest -v tests.test_decisao_a_mao_recusada`: `Ran 19 tests in 91.121s`, `OK`.
- Janela de carga: loadavg 26,64 em 4 CPUs no início; `cpu.stat` do cgroup do início ao fim: nr_periods 2113495 para 2114432, nr_throttled 1853363 para 1854300 (todos os períodos estrangulados).
- Relógio nos dois testes novos: o da espera usa `sleep`, que não gasta processador, então não depende da carga. O quadrático relê cerca de 17 GB no corpo de 1 MB; passar em menos de 0,5 s pediria mais de 34 GB/s (conta feita pela leitura do código, não medida).
- Vermelho antes do verde: o teste da espera não foi executado contra o relógio antigo. Pela leitura, 0,6 s dentro do intervalo medido passa de 0,5 s no `monotonic`. A medição local disso e da margem do quadrático foi barrada por hook e não foi refeita.
- Mutação: nenhuma linha de guarda mudou; a rodada é a do CI (check `mutação (specs do diff)`, verde; log não lido), não repetida aqui.

## Afrouxamento
Afrouxamento real: sim, estreito. O limite (0,5 s), os quatro corpos e a mitigação A11 (um passe linear) seguem iguais, e nenhum controle em produção muda. O teste deixa de ver demora que não gaste processador deste processo (espera de E/S ou trava, processo filho). No caminho medido não vi chamada a processo filho. Motivo: a fila da máquina carregada reprovava o teste sem leitura cara (E900.1363).
