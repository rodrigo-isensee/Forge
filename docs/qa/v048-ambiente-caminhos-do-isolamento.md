---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 8d7a5d71554dc773643704aadc320666fa1eee08
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048-ambiente-caminhos-do-isolamento (E14.1373, parecer E14.1384)

Sem PR para a branch: não afirmo CI verde; a suíte inteira fica para o CI do PR. Escopo: diff contra a base 351dd093 (`scripts/preparar-estacao.sh`, `scripts/jarvis`, `scripts/jarvis-forge`, `tests/test_preparar_estacao.py`, `tests/test_isolamento_caminhos.py`, 2 specs de mutantes). Limite do autor aceito: o bwrap real não aninha no sandbox; os testes usam bwrap falso que emula a recusa de montar sobre o inexistente; a prova real fica para o CI e para o dono.

- suíte: 8d7a5d71554dc773643704aadc320666fa1eee08 rc=0 módulos=test_preparar_estacao,test_isolamento_caminhos

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · o forge-check pr --previo aponta 195 linhas de código, acima do teto de 150 (H1); o PR leva "teto: excedido, 195 linhas, motivo" no corpo.

## Critério → teste → resultado
| Critério (do brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Container novo: pasta ausente | `test_preparar_estacao` (criação 0700) | caminho ausente | passou |
| Atalho sem destino (estado de 02/12) | `test_preparar_estacao`; `test_isolamento_caminhos` | atalho para o nada | passou |
| Atalho válido / já existente | `test_preparar_estacao` | idempotência, tipo errado, dono, modo | passou |
| Prova falhando para com o conserto | `test_jarvis_*_nao_abre_e_mostra_o_conserto` | rc 1, `claude` não chamado | passou |
| Abertura do jarvis e do jarvis-forge | `test_isolamento_caminhos` (5 testes) | com e sem sandbox ligado | passou |
| Nada afrouxa (pastas seguem escondidas) | testes de "não escondido" e atalho fora do home | destino fora de home/persistente = conflito | passou |

## Provas
- `python3 -m unittest tests.test_preparar_estacao tests.test_isolamento_caminhos` (head 8d7a5d71): Ran 27 tests, OK.
- `bin/forge-mutante` nas duas specs (12 mutantes, 6+6): todos `morreu` (preparar-estacao.sh:471,503,507,512,516,578,549,557,561,598; jarvis:67; jarvis-forge:298). Sem sobrevivente. O `forge-mutante` recusa as duas specs numa chamada (ids de pedido diferentes); rodei uma por vez.
- `shellcheck` dos 3 scripts: sem saída; `bash -n` ok.
- `tests.test_sempre_atual`: head 8d7a5d71 = 31 falhas e 2 erros; base pura 351dd093 (clone limpo) = 31 falhas e 4 erros. Falha igual na base: é do ambiente, não da entrega.
- Vermelho: o teste de abertura é módulo novo (não existe na base); a prova de que os testes caem sem a implementação é a morte dos 12 mutantes. `forge-testes --vermelho` não rodado por mim.
