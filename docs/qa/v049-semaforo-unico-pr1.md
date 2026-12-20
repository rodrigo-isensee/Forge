---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-unico-pr1
commit: 6c7ff2d1b9d2fa519711e58660de35e159d31715
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (E1.3016, PR 1608, semáforo único, PR-1)

Diff `5c7addc9..6c7ff2d1` lido contra o PR-1 de `docs/kanban/desenho-semaforo-unico.md` (refatoração: o `forge-mutante` pede a vez pela função única do módulo novo `bin/forge_semaforo.py`, sem comportamento novo). Sem especificação de UX nem contrato de API: as obrigações vêm do desenho (Interface e seção 3) e dos testes já existentes, que são o oráculo ("suíte de hoje verde sem mudar asserção, só listas de cópia").

- ci: 6c7ff2d1b9d2fa519711e58660de35e159d31715 verde

Comentário: `gh pr checks 1608` no head, run 50586358981: suíte 10/10 e as 4 verificações da bateria verdes, `mutação (specs do diff)` verde nas 5 specs do diff (incluindo `tests/mutantes/v049-semaforo-unico-pr1.json`), `teto de pulados` verde. Pendentes só `bateria (espera parecer)` e `pareceres`, a espera dos pareceres de review e QA. A mutação local é recusada por carga; vale a do CI no mesmo head.

## Conferência do diff
- Equivalência do `forge-mutante`: `pedir_a_vez` devolve None para "pega" e "dispensada" e chama `teto_sem_vez` com o texto idêntico ao de antes (`o semáforo da máquina saiu <rc>` e `... passou do prazo ou falhou`). Hook sempre do plugin, `cwd=pasta`, `-s -E`, prazo `FORGE_SEMAFORO_ESPERA_S` (300): igual.
- Asserções: nenhuma mudou nos testes existentes; só as listas de cópia (`forge_semaforo.py` junto de `forge_apoio_testes.py`) em 4 módulos. Nas specs antigas mudaram `arquivo`, `de` e `para` por causa da mudança de lugar, e o mutante continua o mesmo (mesma guarda, mesmos testes que devem cair).
- Mutante por linha de guarda mudada: `vez.estado != "sem_vez"` (SU-M1), `except` com `ValueError` (SU-M2), dispensa por envio, link e hook ausente (SU-M3 a SU-M5), `r.returncode == SAIDA_VEZ` (M1 de `v049-mutante-teto-sem-vez.json`, declarado em `isentas`), `cwd=pasta` e `hook = Path(plugin)` (specs da vez na pasta). Nenhuma linha de guarda sem mutante.
- Fora do desenho: `bin/forge-testes` foi tocado (linha do `MAPA` para `bin/forge_semaforo.py`); o desenho dizia que nenhum PR precisaria. É o que leva o módulo a quem o copia, coberto por `test_forge_semaforo_roda_quem_o_carrega`. Não afrouxa nada.

## Afrouxamento
Nenhum afrouxamento real: nenhuma asserção removida ou enfraquecida, nenhum teste pulado, nenhuma lista de invariantes ou de regra mudada; mutante antigo não perdeu cobertura (só reapontou o arquivo).

## Achados
- A1 (recomendado) docs/kanban/desenho-semaforo-unico.md:95 · a tabela diz que o PR-1 não toca `bin/forge-testes`, mas ele muda o `MAPA` (necessário). Atualizar a linha do PR-1 quando o tech-lead abrir o PR-4. Não devolve.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Vez pega com rc `SAIDA_VEZ`, hook do plugin, cwd na pasta (E1.1457, E1.1490) | `test_forge_semaforo.EsperarAVez.test_rc_saida_vez_e_pega_com_o_hook_do_plugin_na_pasta` | hook da pasta nunca roda | passou |
| Outro rc é sem_vez com `saiu <rc>` | `test_outro_rc_e_sem_vez_com_o_rc_na_causa` | rc 3 (sandbox) | passou |
| Prazo vencido, OSError e espera inválida são sem_vez | `test_prazo_vencido_e_sem_vez`, `test_erro_ao_chamar_e_sem_vez`, `test_espera_invalida_e_sem_vez_sem_rodar_o_hook` | prazo 0,5 s; cwd inexistente; texto no lugar do número | passou |
| Dispensada: envio, hook ausente, link simbólico, sem rodar o hook | `test_sob_o_envio_...`, `test_hook_ausente_...`, `test_hook_link_simbolico_...` | permissão do hook | passou |
| Contrato `SAIDA_*` e `Vez` | `test_contrato_do_modo_rodada` | 0, 3, 4 | passou |
| Exclusão e vivacidade contra o hook real, 4 clientes (seção 4 do desenho) | `test_semaforo_carga` (2 testes) | nenhum par de rodadas sobreposto; teto de tempo | passou |
| Sem a vez, o `forge-mutante` mede a máquina e recusa; segue com folga | `test_forge_mutante_teto` | carga e memória | passou |
| Hook e medida vêm do plugin, não da pasta | `test_mutante_vez_na_pasta` | pasta hostil | passou |
| Pede a vez antes da rodada, respeita o envio | `test_semaforo_rodada` | `FORGE_ENTRADA=push` | passou |
| Mapa leva o módulo a quem o carrega | `test_testes_tocados.Mapa.test_forge_semaforo_roda_quem_o_carrega` | lista de módulos | passou |

## Execução
- Local, 44 testes (`test_forge_semaforo`, `test_semaforo_carga`, `test_forge_mutante_teto`, `test_mutante_vez_na_pasta`, `test_semaforo_rodada`): `Ran 44 tests in 60.815s · OK`, sem pulo.
- Vermelho antes do verde (refatoração, sem vermelho de comportamento no desenho): `bin/forge-testes --vermelho 5c7addc9 --modulos test_forge_semaforo,test_semaforo_carga` saiu `sem veredito=2`. Na base o módulo `forge_semaforo.py` não existe, então os dois módulos novos caem no carregamento (erro do próprio módulo de teste) e não valem como vermelho. A prova de que os testes falham sem a implementação vem da mutação do CI: as 5 specs do diff verdes (todos os mutantes mortos).
- Janela de carga (cgroup, `cpu.stat`, PSI desligado): início `usage_usec 120138466557`, `nr_periods 578684`; fim `usage_usec 120158962886`, `nr_periods 578735`; `nr_throttled 216641` acumulado do nó no fim. A rodada local foi curta (cerca de 80 s); o que decide é a bateria do CI.
- Acessibilidade e E2E: não se aplicam (ferramenta de linha de comando, sem interface).
