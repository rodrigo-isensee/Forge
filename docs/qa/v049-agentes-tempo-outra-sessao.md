---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-agentes-tempo-outra-sessao
commit: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 · PR 1310 (E1.915), `caidos_por_tempo` só marca queda por tempo no registro da sessão do hook

- ci: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d verde

Código testado: `50131605` (cópia própria do head remoto). Diff contra a base `ac3cf44d`: `hooks/agentes.py` (+8 -3), `tests/test_agentes_refila_por_tempo.py`, `tests/mutantes/v049-agentes-tempo-outra-sessao.json`, fragmento de changelog. Rodei só o módulo que o diff toca, `FORGE_SUITE_PROCS=1`; a suíte inteira é do CI.

## Critério → teste → resultado
| Ataque (D1) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 vencido de outra sessão sai sem `tempo` | OutraSessao.test_vencido_de_outra_sessao_sai_sem_virar_interrompido | sessao diferente | passou (cai na base) |
| 2 mesma sessão sem notificação segue `tempo` | test_vencido_da_mesma_sessao_sem_notificacao_segue_tempo | regra de hoje | passou |
| 3 mesma sessão com notificação terminal não vira | test_mesma_sessao_com_notificacao_terminal_nao_vira | terminal | passou |
| 4 sessao ausente, vazia, número, None | test_sessao_ausente_vazia_ou_nao_texto_conta_como_outra | vazio, tipo | passou |
| 5 session_id do hook ausente | test_sem_session_id_no_hook_nada_vira_tempo | vazio, tipo (inclui igual inválido) | passou (cai na base) |
| 6 alheio dentro do prazo segue vigente | test_outra_sessao_dentro_do_prazo_segue_vigente | prazo (teto R-TETO) | passou |
| 7 trava pesado, alheio não vira, o da mesma sessão sim | test_escrita_sob_a_trava_pesado_... | trava | passou (cai na base) |

## Verificação de controle
Nenhum lançamento é liberado ou recusado a mais: `caidos_por_tempo` só alimenta `interrompidos`; o `vigentes` e o `Liberacao` não mudaram no diff. O registro alheio vencido sai do estado pelo `vigentes` (`dentro_do_prazo`), então não segura vaga do teto além do prazo (o ataque 6 prova o lado de dentro). Registro legado sem `sessao` deixa de virar `tempo`, como o cartão manda.

## Provas
- Módulo: `python3 -m unittest tests.test_agentes_refila_por_tempo` · Ran 15 tests, OK.
- Vermelho: `bin/forge-testes --vermelho ac3cf44dc --modulos test_agentes_refila_por_tempo` · `vermelho: base=ac3cf44dc167 head=50131605bb49`; não prova (passa na base)=7; prova (asserção)=3; prova (exceção)=5; nenhum teste cai no HEAD.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-agentes-tempo-outra-sessao.json` · `M1 · morreu · hooks/agentes.py:792`; `M2 · morreu · hooks/agentes.py:792`.
- Cobertura: `bin/forge-mutante --cobertura --base ac3cf44dc` · `coberta · hooks/agentes.py:792 · M1, M2`; a única condição de guarda mudada tem mutante.
