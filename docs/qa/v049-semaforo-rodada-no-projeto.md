---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-rodada-no-projeto
commit: a66d6029bd391b2508ebb6599c41d7c96ee7eeba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 semáforo da rodada no projeto (E1.1304, PR 1381)

- ci: a66d6029bd391b2508ebb6599c41d7c96ee7eeba verde

`gh pr checks 1381` no head: todos os checks concluídos e verdes (suíte partes 1 a 10, instalação, catraca conferência, teto de pulados, pareceres, passos); pendente só `bateria (espera parecer)`, que espera este parecer.

## Achados
- A1 (recomendado) tests/mutantes/v049-semaforo-rodada-no-projeto.json:1 · a rodada de mutantes não rodou aqui (semáforo recusou por carga); os dois mutantes cobrem a guarda de pesado.py:476, mas ficam "declarado, não provado" até rodar com a carga baixa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1286: `--rodada` num projeto (`.forge/versao`, sem `plugin.json`) pega a vez sem o filtro dos pesados | `SemaforoNoProjeto.test_rodada_num_projeto_pega_a_vez` | projeto cujos pesados não listam o comando sintético | passou; cai na base (vermelho) |
| PreToolUse comum no projeto segue filtrado pelos pesados | `SemaforoNoProjeto.test_pretooluse_comum_no_projeto_nao_pega_a_vez` | comando leve (`ls`) não toma a vez nem marca a máquina | passou; guarda de regressão, passa na base por desenho |
| Rodada no clone do Forge segue igual | `SemaforoDaRodada` (13 testes) | regressão do comportamento anterior | passou |

## Cenários e resultado real
Execução manual do hook de `hooks/pesado.py` na cópia de revisão, numa pasta de projeto com `.forge/versao`, sem `plugin.json`, com `pesados` contendo só `npm test`, repo git, `FORGE_MAQUINA` própria:
- `--rodada` (stdin vazio): rc=0, sem saída; a vez do projeto gravada (`comando: .githooks/pre-push --suite`, `tool_use_id: rodada-3`) e a máquina com `pesado.json` e `.trava`.
- chamada comum, PreToolUse de `ls`: rc=0, sem saída; sem vez no projeto e sem pasta da máquina.
- chamada comum, PreToolUse de `npm test` (listado nos pesados): rc=0; vez tomada no projeto e na máquina, filtro preservado.

Testes afetados: `python3 -m unittest tests.test_semaforo_rodada` -> 14 testes, OK.

Vermelho antes do verde (`forge-testes --vermelho e8136320c61816baf09855d97683def65c87a37d --modulos tests.test_semaforo_rodada`):
```
vermelho: base=e8136320c618 head=a66d6029bd39 módulos=test_semaforo_rodada (restrito por --modulos)
tests.test_semaforo_rodada.SemaforoNoProjeto.test_rodada_num_projeto_pega_a_vez · H=ok · B=falha · prova (asserção)
tests.test_semaforo_rodada.SemaforoNoProjeto.test_pretooluse_comum_no_projeto_nao_pega_a_vez · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=13; prova (asserção)=1
```

Cobertura de mutantes (`forge-mutante --cobertura --base e8136320c61816baf09855d97683def65c87a37d`):
```
coberta · hooks/pesado.py:476 · tests/mutantes/v049-semaforo-rodada-no-projeto.json (dois mutantes) · declarado, não provado
```
A única linha de guarda mudada tem os dois mutantes (rodada sem o filtro; filtro removido para o comum).

Rodada de mutantes (`forge-mutante tests/mutantes/v049-semaforo-rodada-no-projeto.json`), recusada duas vezes, sem contornar:
```
pesado: semáforo indisponível no sandbox (pasta da máquina não grava): a vez é do PreToolUse da chamada externa; confira `forge-pesado status` antes de rodar
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado; tente de novo quando a carga baixar.
```
Nada executou: não há sobrevivente, mas também não há prova de morte (ver A1). Pelo vermelho, o teste que mata o primeiro mutante já cai quando o filtro volta a valer (a base é esse estado); o do segundo mutante é guarda de regressão.

Fora do escopo desta rodada: acessibilidade e E2E (hook sem interface); não houve teste pulado.
