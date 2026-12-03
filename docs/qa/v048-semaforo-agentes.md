---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 84e18d4f277a8a037bcfc4ef7009731269d6c755
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 semáforo da rodada pesada (E14.1453, PR 1143)

- ci: 84e18d4f277a8a037bcfc4ef7009731269d6c755 verde

Revalidação (E14.1480) no head 84e18d4f, só o delta desde o parecer anterior (8aa3f0a7): hooks/pesado.py (e_ancestral, RODADA, retorno antecipado do --rodada sob a vez da própria sessão), tests/test_semaforo_rodada.py e tests/mutantes/v048-semaforo-agentes.json. O CI do head está verde (fora os checks que esperam parecer); a suíte inteira não foi rerrodada. O texto abaixo, até a seção da revalidação, é do parecer de 8aa3f0a7.

## Critério → teste → resultado
| Critério (O7-SEMAFORO-PESADO) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| forge-testes dirigido pede a vez antes da rodada | test_forge_testes_pede_a_vez_antes_do_teste | ordem (vez antes do teste) | passou; prova (cai na base) |
| forge-mutante pede a vez | test_forge_mutante_pede_a_vez_antes_da_rodada | n/a | passou; prova (cai na base) |
| sob o envio (FORGE_ENTRADA=push) não pede de novo | test_sob_o_envio_nao_pede_de_novo | vez dupla | passou; controle (passa na base) |
| espera e nunca falha: semáforo com saída 3 | test_semaforo_que_falha_nao_barra_a_rodada | falha do hook | passou; prova |
| teto: semáforo travado é encerrado, a rodada segue | test_semaforo_que_passa_do_teto_e_encerrado_e_a_rodada_segue | prazo de 300 s (1 s no teste) | passou; prova |
| hook ausente ou symlink: a rodada segue sem rodar o hook | test_hook_ausente_ou_symlink_nao_barra_a_rodada, test_forge_mutante_com_symlink_nao_roda_o_hook | symlink, ausência | passou |
| pasta da máquina não gravável (sandbox): pula sem erro | test_pasta_da_maquina_so_leitura_nao_pede_a_vez, test_pasta_da_maquina_nao_gravavel_pula_sem_erro | pasta sem escrita | passou |
| o hook real com --rodada grava a vez | test_o_hook_com_rodada_pega_a_vez | controle dos dois acima | passou; prova |
| mapa de testes cobre o novo teste | test_testes_tocados, test_afetados_catraca_custo (linhas mudadas) | MAPA | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 7b9a4b063cea7fb4821366801f362cbe9a22dc91 --modulos test_semaforo_rodada` saiu 0, `base=7b9a4b063cea head=8aa3f0a7db3d`: 5 testes provam (4 por asserção, 1 por API ausente) e 4 passam na base, que são controles negativos (envio, hook ausente, symlink, pasta não gravável); nenhum cai no HEAD.
- Mutação: `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json` saiu 0, SR-M1 a SR-M10 todos `morreu`. `--cobertura --base 7b9a4b063cea` lista toda condição mudada como coberta, e hooks/pesado.py:481 isenta com justificativa (pasta padrão da máquina, só aponta para o HOME real); nenhuma linha de guarda sem mutante.
- Testes afetados à mão no head: `python3 -m unittest tests.test_semaforo_rodada tests.test_testes_tocados tests.test_afetados_catraca_custo tests.test_pre_push_semaforo tests.test_pesado_fila` deu `Ran 265 tests in 366.488s`, `OK (skipped=1)`. O pulado é um só, em módulo que o diff não escreveu; não conta como aprovado.
- Diff lido: `esperar_a_vez` em forge-testes e forge-mutante só roda com módulos ou suíte dirigida, respeita FORGE_ENTRADA=push, recusa symlink, tem teto por FORGE_SEMAFORO_ESPERA_S e trata OSError, ValueError e TimeoutExpired; `evento_da_rodada` devolve None sem pasta gravável. Sem bug encontrado.
- Acessibilidade e E2E de navegador: não se aplicam (sem interface).
- A suíte inteira e o check `bateria` não foram citados naquele head (8aa3f0a7): o CI não rodou nele; o head atual está na revalidação abaixo.

## Revalidação no head 84e18d4f (delta)
- Delta lido (forge-check parecer delta): e_ancestral(pid) segue /proc/PID/stat até 64 níveis, para no pid <= 1 e devolve False sem /proc legível ou com pid None; principal retorna cedo só com RODADA, trava em dict, ancestral e vez viva. Sem bug: o ramo só dispensa a espera da própria vez da sessão que lançou a rodada.
- O teste da S1 (test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera) não tem mais skip: a cadeia de pais e a vida do pid vão injetadas, com controle (de outra sessão, a vez se espera, >= 3 s). Os 12 testes do módulo rodaram ok, nenhum pulado.
- Vermelho: `bin/forge-testes --vermelho 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c --modulos test_semaforo_rodada` saiu 0, base=8aa3f0a7db3d head=84e18d4f277a: test_ancestral_segue_os_pais_do_proc prova (API ausente), test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera prova (asserção), 10 controles passam na base, nenhum cai no HEAD.
- Mutação: `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json --base 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c` (base=8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c ... rev=84e18d4f277a) saiu com SR-M1 a SR-M14 todos morreu. SR-M11 (pesado.py:257), SR-M12 (432), SR-M13 (259) e SR-M14 (510) cobrem as guardas novas; SR-M8 foi refeito para a linha do if RODADA (513). Nenhuma guarda do delta sem mutante, nenhum sobrevivente.
- Valor esperado trocado em tests/test_testes_tocados.py: o mapa de bin/forge-mutante cita test_semaforo_rodada e os dois testes (o do mapa e o do arquivo renomeado) esperam esse módulo, coerentes entre si e com o mapa; a troca não está no delta desde 5c701c5a e passou no CI do head.
- CI do head (gh pr checks 1143 em 84e18d4f): suíte (partes 1 a 10), teto de pulados, bateria (passos, python 3.14, verificações longas, espera parecer), catraca (conferência) e instalação, todos pass.
