---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: d0e9eb5060f78584373d73ae5cbba3d1e4de2f12
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048 VOLTAS-REVISOR-WT-RUIDO (E14.1535)

- ci: d0e9eb5060f78584373d73ae5cbba3d1e4de2f12 verde

Escopo: diff de `bin/forge-check` (`cmd_pr`), a linha em `FORGE_CHECK` de `bin/forge-testes`, o teste novo e a spec de mutantes. Suíte inteira não rodada aqui (carga da máquina); vale o CI do head. `bateria (espera parecer)`, `bateria` e `catraca` esperam o parecer e não reprovam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Vários shas ilegíveis viram uma linha (1.º sha e contagem) | `test_varios_shas_ilegiveis_dao_uma_linha_com_a_contagem` | sha repetido conta uma vez; rc != 0 (agrupar não afrouxa) | passou |
| Um sha ilegível segue sem contagem | `test_um_sha_ilegivel_segue_sem_contagem` | limite 1 (sem " e mais") | passou |
| Parecer que falta ou reprovado não some | linhas dos `exigidos` seguem após o `saida.append` (leitura do diff) | n/a | conferido |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 8adc3059d9b567b2d5a501431c07b3edf2786973 --modulos test_voltas_revisor_wt_ruido` rc=0: `vermelho: base=8adc3059d9b5 head=d0e9eb5060f7`; o teste das várias linhas "prova (asserção)"; o do sha único "não prova (passa na base)", pois descreve o comportamento que já existia e guarda o limite de 1 contra o mutante VR-M2 (aceito, é fronteira).
- Mutação (carga 2,58 < 8), spec do item, um mutante por guarda mudada (`if ilegiveis`, dedupe, `len > 1`), as três cobertas:
  - `VR-M1 · morreu · bin/forge-check:2230`
  - `VR-M2 · morreu · bin/forge-check:2232`
  - `VR-M3 · morreu · bin/forge-check:2231`
  - rc=0, sem sobrevivente.
- CI do head d0e9eb50: tudo verde (suíte 10 partes, instalação, verificações longas, catraca) fora `bateria (espera parecer)` pendente, que espera este parecer.
