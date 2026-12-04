---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: 65d4b010bb6ad8dfddafc21323d089f256b206ba
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048 VOLTAS-REVISOR-WT-RUIDO (E14.1535)

- ci: 65d4b010bb6ad8dfddafc21323d089f256b206ba verde
- suíte: 65d4b010bb6ad8dfddafc21323d089f256b206ba rc=0 módulos=test_testes_tocados,test_voltas_revisor_wt_ruido,test_forge_check_volta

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

## Revalidação no head 65d4b010 (só o delta)
- Delta: merge da develop 9b5679d6; o `forge-check parecer delta` lista no domínio bin/forge-check e bin/forge-testes (sem o que veio da base). A resolução do conflito em bin/forge-testes:166 mantém test_forge_check_volta e test_voltas_revisor_wt_ruido na tupla FORGE_CHECK (lido no head); o código de cmd_pr do item não mudou.
- Testes rodados: unittest tests.test_testes_tocados, 217 testes OK (skipped=1, /proc de outro namespace no sandbox, alheio ao item); tests.test_voltas_revisor_wt_ruido e tests.test_forge_check_volta, 8 testes OK.
- Mutantes não repetidos: o código guardado pelo item não mudou no delta (os de d0e9eb50 seguem válidos); o merge só traz linhas da develop.
- CI do head 65d4b010 (gh pr checks 1156): suíte 1 a 10 de 10, instalação, passos, verificações longas, catraca e árvore provada pass; teto de pulados pendia na leitura; bateria e catraca esperam este parecer.
