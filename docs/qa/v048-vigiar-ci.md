---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: c759c2488f940e6e7f23ad915d564f22c7f0f9e7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 vigia do CI (E14.218, O6 PR-2)


## Critério → teste → resultado
Sem especificação de UX: critérios do brief (saída 0 verde, 1 com vermelhos, 0/1 em MERGED/CLOSED, 2 em erro).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| verde depois de pendente, 0 | test_pendente_e_depois_verde_sai_com_0 | pendente, 3 leituras | passou |
| vermelho, 1, com nomes (run e status) | test_um_vermelho_sai_com_1_e_o_nome | lista ordenada | passou |
| sem teto de tempo | test_a_espera_nao_falha_por_tempo | 41 leituras | passou |
| agregador que espera parecer | test_agregador_em_espera_de_parecer_nao_segura_a_espera | nomes reais do workflow | passou (agora com os nomes reais, teste lê os workflows) |
| MERGED 0, CLOSED 1 | test_pr_fora_de_open_encerra | estados | passou |
| erro do gh, JSON ruim, não objeto, 2 | test_gh_que_falha_ou_resposta_ilegivel_sai_com_2, test_sem_gh_no_path_sai_com_2 | rc do gh, ilegível, sem gh | passou |
| item do rollup que não é objeto | test_item_do_rollup_que_nao_e_objeto_fica_de_fora | tipo | passou |
| alvo inválido não chama o gh | test_alvo_invalido_nao_chama_o_gh | injeção | passou (passa também na base, não prova sozinho; sem consequência) |
| skill aponta o comando | leitura do diff de skills/esperar-estado/envio-longo.md | n/a | passou (texto relido no c759c248: agregadores com os nomes reais) |

## Revalidação da volta 1 (delta a27039a7..c759c248)
- A1 do QA (1.ª rodada), decisão do autor: concordo e retiro o A1 como escrito. Li ci.yml:569-621: o job "bateria (pareceres)" sai verde quando só falta o parecer (rc 3), e quem renomeia o agregador é "bateria (espera parecer)" (ci.yml:681); a catraca vira "catraca (espera rótulo)" (catraca.yml:70). "bateria (pareceres)" reprovado é defeito real ou verde velho (ci.yml:578-583), então seguir vermelho é o certo. Meu achado partiu de nome errado do job de espera.
- A2 fechado: test_agregadores_do_vigia_sao_os_dos_workflows lê ci.yml e catraca.yml e compara com ESPERA; o rollup dos testes usa os nomes reais.
- Rollup vazio ou sem bateria e catraca segue pendente (test_rollup_vazio_ou_ausente_segue_esperando, test_rollup_sem_os_exigidos_segue_esperando). STALE reprova (test_stale_e_reprovado). Estado desconhecido sai fim=erro e 2 (test_estado_desconhecido_sai_com_erro_2). Nome escapado (test_nome_de_check_com_controle_sai_escapado). Opção --exige (test_exige_troca_os_checks_exigidos).
- vermelho: base=a27039a7ccf1 head=c759c2488f94 módulos=test_vigiar_ci; 7 provam (asserção), 1 prova (API ausente), 1 sem veredito (test_agregador_em_espera_de_parecer_nao_segura_a_espera: erro na base por depender do helper novo; coberto pelos mutantes M14, M15, M22, M24), 9 herdados passam na base.
- mutantes: 4 specs com --base a27039a7ccf1430f180c2c14d4feeda271277298: M1 a M25 morreram (M8, M13, M14, M15, M22, M24, M25 por erro do teste declarado, que passa sem o mutante); --cobertura sem condição sem mutante.
- ci: c759c2488f940e6e7f23ad915d564f22c7f0f9e7 verde (gh pr checks: tudo concluído e verde fora bateria (pareceres), bateria e catraca como o brief manda; 5 partes da suíte, instalação, bateria passos, python e verificações longas passaram).

