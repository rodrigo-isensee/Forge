---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-semaforo
commit: a6a2565ef798099bcec1ec377527563fdef5c42c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, módulo só com as fixtures de PID e da trava do pesado (E900.619, PR 1930)

Aprovado. O módulo novo roda 18 fixtures do `agentes` e 26 do `pesado`, falha com um defeito em cada um dos dois hooks e não tira nada do `tests/test_hooks.py`.

- ci: a6a2565ef798099bcec1ec377527563fdef5c42c verde

CI lido por `gh pr checks 1930`: concluídos com sucesso ou pulados; a `bateria` esperava o parecer.

afrouxamento real: não. O diff soma um teste e um nome na lista `REAPROVEITAM_O_LOTE` de `bin/forge-testes`, que só acrescenta o módulo ao plano de quem pede o `test_hooks`. Nenhum hook, teto, catraca ou teste existente muda, e nenhuma asserção sai.

## Critério → teste → resultado
| Critério (E900.619) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Defeito em `hooks/agentes.py` derruba o módulo | `tests/test_hooks_lote_pid.py` em cópia alterada | sessão morta | falhou, 2 fixtures |
| Defeito em `hooks/pesado.py` derruba o módulo | o mesmo, em outra cópia | vez ocupada por outra sessão ou agente | falhou, 10 fixtures |
| Pulo do sandbox não esconde caso no CI | o mesmo, com o sinal de CI ligado | `sinais_de_ci` | os 2 casos rodam |
| Só as fixtures de PID e da trava | contagem por hook e predicado `depende_de_pid_ou_trava` | mínimos 18 e 26 | 18 e 26 |
| Nada sai do `test_hooks` | `git diff` da base ao head | n/a | arquivo fora do diff |
| Quem reaproveita o lote entra no mapa | `tests/test_testes_tocados.py` | n/a | 256 testes, OK |

## Cenários e resultado real

### Sem alteração
`python3 -m unittest -v tests/test_hooks_lote_pid.py`: 1 teste, OK, 2 pulados, em 17,7 s. Os pulados são `agentes/inicio-casa-reserva-da-sessao-e-mantem-pid` e `agentes/inicio-so-casa-reserva-da-mesma-sessao`, porque o sandbox não lê o namespace de PID do processo pai.

`python3 -m unittest tests/test_testes_tocados.py`: 256 testes em 485,7 s, OK, 1 pulado por causa do sandbox (`/proc` de outro namespace).

### Defeito provado em cópia, sem commit
| Alteração | Saída |
|---|---|
| `hooks/agentes.py:486-487`: `sessao_morta` devolve False para o processo que já não existe | rc=1, `FAILED (failures=2, skipped=2)`: `agentes/duplicado-de-sessao-morta-libera` e `agentes/sessao-morta-libera` |
| `hooks/pesado.py`: `ocupada` devolve sempre False | rc=1, `FAILED (failures=10, skipped=2)`, todas do `pesado`, entre elas `pesado/outra-ativa-espera-e-segue`, `pesado/outro-agente-da-sessao-espera` e `pesado/teto-diz-a-posicao` |

Essas falhas são o vermelho do teste novo: o diff não muda hook, então não há versão anterior do código em que ele caia.

### Os pulos no CI
`executar_em_lote` não pula nada quando `CI` ou `GITHUB_ACTIONS` está ligado. Com `CI=true` neste sandbox, os 2 casos rodaram e falharam por não haver `pidns` no registro (rc=1, `FAILED (failures=2)`, nenhum pulado). No CI, portanto, um defeito neles aparece como falha, não como pulo.

O CI do head está verde nas 10 partes da suíte e no teto de pulados. O log das partes não foi lido; que o módulo entra na divisão vem da descoberta por `test*.py` de `scripts/suite-partes.py`.

## Carga
Máquina carregada durante toda a rodada: `cpu.stat` com `nr_throttled` de 491892 (antes do módulo novo) a 498707 (depois do `test_testes_tocados`). Nenhum dos resultados mede velocidade.

## Fora deste parecer
Suíte completa e mutação por spec: as do CI. O diff não muda condição de guarda, e não há lista de mutantes declarada para o pedido.
