---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-papel-apos-reinicio
commit: d63cd95a947c2cd7d9aaa874221647e8b42f0d38
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 papel após reinício (E14.279)

- ci: d63cd95a947c2cd7d9aaa874221647e8b42f0d38 verde

## Achados
- A1 (recomendado) hooks/vigia.py:586 · o corte `agente[:LIMITE_AGENTE]` (100) não tem teste nem mutante; trocar o limite ou tirar o corte não derruba nada. Cartão: asserir o tamanho gravado com um agent_type longo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief: SessionStart com agent_type grava só esse valor por session_id; compact sem agent_type segue Jarvis | `test_startup_do_jarvis_e_compact_sem_agent_type_seguem_jarvis` (M1) | outra session_id cala | passou; vermelho na base (asserção) |
| agent_type do evento prevalece sobre o lembrado | `test_agent_type_do_evento_prevalece` | evento com outro papel | passou (passa na base: guarda de não regressão, coberta por M1/M23) |
| Startup sem agent_type não grava e cala (L28a) | `test_startup_sem_agent_type_nao_grava_e_cala` (M5) | agent_type ausente | passou |
| session_id que não é texto cala sem levantar | `test_session_id_que_nao_e_texto_cala` (M2) | tipo errado | passou |
| Arquivo ilegível ou não-objeto: cala e o startup refaz | `test_arquivo_ilegivel_...`, `test_arquivo_que_nao_e_objeto_...` (M3, M4, M6, M7) | JSON inválido, lista | passou; vermelho na base (asserção) |
| Pasta de estado ilegível cala | `test_pasta_de_estado_ilegivel_cala` (M3) | OSError | passou |
| Últimas 32 sessões, só o papel | `test_guarda_so_as_ultimas_sessoes_e_so_o_papel` | 32 e 32+5 | passou; vermelho na base (API ausente) |
| M23 de v0480-vigia-time-parado-4 realinhado ao novo `return` | `forge-mutante` da spec | n/a | morreu |

## Cenários e resultado real
- Diff lido contra a base 62d6f42f: `hooks/vigia.py` (+`lembrar_papel`, `papel_lembrado`, chamada no fim de `iniciar`), `hooks/decisao.py` só docstring, testes e specs. Sem outro arquivo de produção.
- Vermelho antes do verde: `bin/forge-testes --vermelho 62d6f42f1c5d68e539b52269f274d5dc5e821883 --modulos tests.test_vigia`: `vermelho: base=62d6f42f1c5d head=d63cd95a947c módulos=test_vigia`; revertidos à base `changelog.d/v048-papel-apos-reinicio.md, hooks/decisao.py, hooks/vigia.py`; `prova (asserção)=3, prova (API ausente)=1, não prova (passa na base)=16` (os 4 de `PapelAposReinicio` que passam na base são guardas do comportamento antigo; os mutantes os cobrem).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-papel-apos-reinicio.json` rc=0, M1 a M7 morreram (M1 por asserção; M2 a M7 por erro do teste sob o mutante com o controle verde, que o forge-mutante conta como morte, e não por asserção como o brief esperava). `v0480-vigia-time-parado-4.json`: M23 morreu. `--cobertura --base 62d6f42f...`: toda condição mudada tem mutante declarado, e a rodada acima os prova.
- Local: `python3 -m unittest tests.test_vigia tests.test_vigia_parado`: 42 testes, OK. Suíte inteira: só no CI.
