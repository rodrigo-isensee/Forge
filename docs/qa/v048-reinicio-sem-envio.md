---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 reinício sem envio (O6 PR-1)

Escopo: `scripts/jarvis-forge` recusa abrir a sessão (sai 1) com commit fora do remoto ou cópia suja no `~/Forge` e nas cópias das branches registradas no `agentes.json` nas últimas 24 h. Obrigação: pedido E14.160 (sem especificação de UX; o plano nasce do pedido).

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Commit fora ou sujeira no clone da branch registrada recusa, com comandos | test_recusa_abrir_com_trabalho_nao_enviado_no_clone_da_branch | commit fora e sujo juntos | passou |
| Só commit fora ou só sujeira no ~/Forge recusa | test_recusa_so_com_commit_fora_ou_so_com_sujeira_no_forge | cada condição isolada | passou |
| Registro com mais de 24 h não conta | test_abre_quando_o_registro_passou_de_24_h | logo fora do limite (25 h) | passou |
| Clone em outra branch não conta | test_abre_quando_o_clone_esta_em_outra_branch | branch diferente | passou |
| Worktree da branch registrada conta, a de outra não | test_worktree_da_branch_registrada_conta_e_a_de_outra_nao | branch igual e diferente | passou |
| Registro torto não esconde o válido | test_registro_torto_nao_esconde_o_registro_valido | não objeto, `desde` não numérico, branch não texto | passou |
| Worktree que sumiu não conta | test_worktree_que_sumiu_nao_conta | pasta inexistente | passou |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho` no módulo `test_forge` inteiro estourou o prazo (600 s por cópia): sem veredito, não vale. Fiz à mão: `scripts/jarvis-forge` da base `c6edfe252eb2` na cópia, `python3 -m unittest -k recusa -k abre_quando -k worktree -k registro_torto test_forge.JarvisForgeVigente`: Ran 11, FAILED (failures=7, subtestes), nos 4 testes novos de recusa (clone da branch, ~/Forge, worktree da branch registrada, registro torto); os 3 de "abre" passam na base por natureza (guardam a ausência de falso positivo). Restaurado o HEAD: Ran 11, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-reinicio-sem-envio.json tests/mutantes/v048-reinicio-sem-envio-2.json` (rev=fbe7c9f0bff5): M1 a M11 `morreu`; M12 e M13 `equivalente`. Saída 0.
- M12 (regex da contagem): aceito. Sem ela, `[ "" -gt 0 ]` falha com rc 2 dentro do `if`, que vale falso; só muda a mensagem no stderr.
- M13 (git que falha devolve vazio): aceito. Falha de git não escreve no stdout e a linha vazia não casa com branch nem com `worktree `.
- `forge-mutante --cobertura --base c6edfe25`: `não coberto: scripts/jarvis-forge` (shell não é analisado pela ferramenta; os 11 mutantes cobrem à mão as linhas de guarda: M2-M5 recusa, M6-M11 filtro de 24 h, branch e worktree, M1 a chamada).
- Diff conferido: o código só toca `scripts/jarvis-forge`, testes e mutantes; o `--dev` mantém o ~/Forge conferido e a vigente intocada.

## Revalidação (volta 1, delta fbe7c9f0..6e3e4d29)
Domínio lido por `forge-check parecer delta`: `scripts/jarvis-forge`, `tests/test_forge.py`, mutantes `-2` e `-3`, changelog. Critério → teste → resultado do delta:

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 segurança: config com core.fsmonitor ou filter.*.clean recusada sem rodar status | test_clone_com_config_que_roda_comando_recusa_sem_rodar (subtestes das duas chaves) | config que executa comando, em repositório descartável | passou |
| A1: status do ~/Forge não executa o fsmonitor | test_forge_com_fsmonitor_nao_roda_o_comando_no_status | `-c core.fsmonitor=false` | passou |
| A1 review: develop, homolog, main e HEAD solto sem sugerir push | test_commit_local_em_branch_protegida_nao_sugere_envio (3 subtestes) | branches protegidas | passou |
| A2 segurança: caminho e branch citados com printf %q | test_comando_sugerido_cita_caminho_e_branch_para_o_shell | metacaracteres de shell | passou |
| A2 review: aviso quando o agentes.json não é lido | test_avisa_quando_nao_le_o_agentes_json | leitura falha | passou |

- Vermelho (à mão: `scripts/jarvis-forge` de fbe7c9f0 na cópia, depois restaurado ao head): os 5 testes novos caem na base (4 testes: `FAILED (failures=6)`; config que roda comando: `FAILED (failures=2)`, chaves core.fsmonitor e filter.x.clean). No head, os 13 testes do filtro: `Ran 13 OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-reinicio-sem-envio.json tests/mutantes/v048-reinicio-sem-envio-2.json tests/mutantes/v048-reinicio-sem-envio-3.json --processos 3 --base fbe7c9f0bff5f603cd1e6f25a0862b48733b2ae7` (`base=fbe7c9f0bff5 mb=fbe7c9f0bff5 rev=6e3e4d29cbb8`): M1 a M11 e M14 a M22 `morreu`; M12 e M13 `equivalente` (aceitos na 1ª rodada). Saída 0; os 9 novos mortos pela asserção.
- Linhas de guarda mudadas conferidas contra a lista: recusa por config (M14 a M16), `-c core.fsmonitor=false` (M17), branches protegidas (M18), `%q` da branch (M19) e do caminho (M20), saída sem agentes.json (M21), aviso (M22). Nenhuma sem mutante.
- A leitura da config usa `git config --includes --name-only --get-regexp`, que não executa nada; `rev-list` e `symbolic-ref` não rodam comando da config. Ficam fora do regex só chaves que agem em outros comandos (hooks, pager), que o status não aciona.
- CI lido em gh pr checks do PR 988: suíte partes 1 a 5, bateria passos, python 3.14 e verificações longas, instalação, árvore já provada na develop, catraca e catraca (conferência) em pass; bateria (pareceres) fora da conta.
- ci: 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0 verde
