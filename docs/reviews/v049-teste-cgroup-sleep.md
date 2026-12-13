---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-cgroup-sleep
commit: bd5af80011101118fb19dab01c04372d67164f71
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1356, PR 1384, teste da medida do cgroup)

## Escopo lido
- Base-sha 75801b38 até o head bd5af800: um commit (`fix(testes): medida do cgroup troca só o time do módulo agentes (v049 E1.1341)`), dois arquivos: `tests/test_agentes_medida_cgroup.py` (+25/-2) e o fragmento `changelog.d/v049-teste-cgroup-sleep.md`.
- Item do Entregar do autor (E1.1341) tem commit; sem código de produção no diff, sem guarda nova ou mudada, logo sem mutante a declarar.

## CI
- ci: bd5af80011101118fb19dab01c04372d67164f71 verde

`gh pr checks 1384` no head: todos `pass` (suíte 1 a 10/10, bateria passos, verificações longas, python 3.14, instalação, catraca e conferência, teto de pulados); só `bateria (espera parecer)` pendente, que espera este parecer.

## Verificação
- Causa: `mock.patch.object(agentes.time, "sleep", ...)` troca o atributo do módulo `time` global, visto pelo processo inteiro; qualquer `time.sleep` de outro código no mesmo processo do CI entrava em `self.sleep.call_args_list`. O conserto troca só o nome `time` dentro de `hooks/agentes.py` por um embrulho que delega tudo ao `time` real menos o `sleep`; correto e mais estreito que antes.
- `hooks/agentes.py` usa `time` só pelo nome do módulo (`import time`, linha 81; sem `from time import`), então o embrulho cobre `time.time`, `monotonic`, `strftime` e `localtime` por `__getattr__`. O `mock.patch.object(agentes.time, "time", ...)` do teste da linha 127 passa a valer só no embrulho, também mais estreito.
- Teste novo rodado (`python3 -I tests/test_agentes_medida_cgroup.py`): 22 testes, OK.
- Falha antes: com o `setUp` antigo (patch global) aplicado ao arquivo novo, `test_sleep_de_outro_lugar_no_processo_nao_conta` falha com `Expected 'sleep' to not have been called. Called 1 times.`; o teste prova o defeito e não lê texto de fonte.
- Tamanho: só teste e fragmento; o teto H1 não se aplica.

## Parecer
Aprovado. O diff faz o que o E1.1341 pede, nem mais nem menos: isola o `sleep` simulado no módulo medido, com teste que falha no patch antigo e passa no novo, e CI do head verde fora o check que espera o parecer.
