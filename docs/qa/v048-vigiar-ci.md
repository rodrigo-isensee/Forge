---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: a27039a7ccf1430f180c2c14d4feeda271277298
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 vigia do CI (E14.218, O6 PR-2)

## Achados
- A1 (bloqueante) bin/forge-vigiar-ci:21 · ESPERAM_PARECER traz nomes que não são os do CI: o job de espera se chama `bateria (pareceres)` (ci.yml:569) e a catraca, `catraca (conferência)` e `catraca (espera rótulo)`. Sem parecer ou rótulo o vigia sai com fim=vermelho (1) ou espera sem fim.
- A2 (recomendado) tests/test_vigiar_ci.py:67 · O teste do agregador usa nomes inventados (`pareceres`, `bateria (espera parecer)`), por isso passou sem pegar A1; use no rollup os nomes reais dos jobs do ci.yml e do catraca.yml.

## Critério → teste → resultado
Sem especificação de UX: critérios do brief (saída 0 verde, 1 com vermelhos, 0/1 em MERGED/CLOSED, 2 em erro).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| verde depois de pendente, 0 | test_pendente_e_depois_verde_sai_com_0 | pendente, 3 leituras | passou |
| vermelho, 1, com nomes (run e status) | test_um_vermelho_sai_com_1_e_o_nome | lista ordenada | passou |
| sem teto de tempo | test_a_espera_nao_falha_por_tempo | 41 leituras | passou |
| agregador que espera parecer | test_agregador_que_espera_parecer_nao_segura_a_espera | nomes do código, não os reais | passou, mas ver A1 |
| MERGED 0, CLOSED 1 | test_pr_fora_de_open_encerra | estados | passou |
| erro do gh, JSON ruim, não objeto, 2 | test_gh_que_falha_ou_resposta_ilegivel_sai_com_2, test_sem_gh_no_path_sai_com_2 | rc do gh, ilegível, sem gh | passou |
| item do rollup que não é objeto | test_item_do_rollup_que_nao_e_objeto_fica_de_fora | tipo | passou |
| alvo inválido não chama o gh | test_alvo_invalido_nao_chama_o_gh | injeção | passou (passa também na base, não prova sozinho; sem consequência) |
| skill aponta o comando | leitura do diff de skills/esperar-estado/envio-longo.md | n/a | passou (a lista de agregadores no texto repete A1) |

## Cenários e resultado real
- Defeito A1 reproduzido (carga do módulo, veredito com nomes reais): rollup com suíte verde e `bateria (pareceres)` COMPLETED/FAILURE dá `('fim=vermelho: bateria (pareceres)', 1)`; com `bateria (pareceres)` e `catraca (conferência)` IN_PROGRESS dá `None` (espera sem fim). No PR #991 vivo o rollup traz exatamente esses nomes, ainda pendentes. O vigia, no uso para o qual existe (esperar o CI com o parecer ainda por vir), avisa vermelho falso ou não termina.
- vermelho: base=5e366f6024bf head=a27039a7ccf1 módulos=test_vigiar_ci; 8 provam (asserção), 1 não prova (test_alvo_invalido_nao_chama_o_gh, passa na base).
- mutantes (3 specs, 18): M1 a M18 morreram (M13 por erro/tempo, como declarado). Lista conferida contra o diff: uma condição por linha de guarda, sem linha sem mutante; nenhum mutante cobre o conjunto ESPERAM_PARECER contra os nomes reais, que é o buraco de A1.
- ci: a27039a7ccf1430f180c2c14d4feeda271277298 pendente: `gh pr checks 991` na leitura tinha 5 checks pending (suíte, bateria passos, instalação, catraca, bateria pareceres); sem verde para gravar.

## Volta
Corrigido A1 (nomes reais, de preferência por prefixo `bateria (` e `catraca (`), com teste vermelho antes do verde no rollup com os nomes reais e mutante no conjunto, o reteste é só o delta.
