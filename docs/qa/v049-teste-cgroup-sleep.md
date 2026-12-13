---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-cgroup-sleep
commit: bd5af80011101118fb19dab01c04372d67164f71
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 (teste da medida do cgroup, E1.1341 / PR 1384)

- ci: bd5af80011101118fb19dab01c04372d67164f71 verde

Diff: só `tests/test_agentes_medida_cgroup.py` e o fragmento de changelog; nenhum código de produção. Sem suíte nem mutação (brief); o CI do head lê-se pelo `gh pr checks 1384`: tudo verde, fora `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1341: o teste não conta o `sleep` de outros testes do mesmo processo | `test_sleep_de_outro_lugar_no_processo_nao_conta` (novo) | um `time.sleep` fora de `hooks/agentes.py`, antes e durante a medida | passou |
| Comportamento da medida preservado (os 21 testes antigos) | `MedidaDoCgroup` inteira | `sleep` simulado só no time de `agentes` (1 chamada, cerca de 1 s) | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_agentes_medida_cgroup`: 22 testes, OK; repetido 3 vezes, sempre OK (sem instabilidade vista).
- Vermelho (feito à mão, pois a correção está no próprio teste e `forge-testes --vermelho 75801b38 --modulos test_agentes_medida_cgroup` sai "nenhum teste prova a mudança", `não prova (passa na base)=22`, já que a base herda o teste do HEAD): o teste novo contra o `setUp` antigo (`mock.patch.object(agentes.time, "sleep")`) cai com `AssertionError: Expected 'sleep' to not have been called. Called 1 times.` (`FAILED (failures=1)`); com o `setUp` do head passa. O teste guarda o defeito: trocar `agentes.time.sleep` troca o `time.sleep` do processo.
- `TempoSoDoAgentes.__getattr__` delega ao `time` real; o sleep simulado é só o de `agentes`.

Janela de carga: não se aplica (teste unitário sem medida de velocidade nem E2E).
