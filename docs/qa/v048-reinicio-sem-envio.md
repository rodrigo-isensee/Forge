---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 34679731842a9984e0fd7f505ecfd7cbbe981cff
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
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
- (volta 1) ci: 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0 verde

## Revalidação (volta 2, delta 6e3e4d29..284bbd43)
Domínio lido por `forge-check parecer delta` (sem o que veio da develop): `scripts/jarvis-forge`, `tests/test_forge.py`, mutantes `-2`, `-3` e `-4` (o resto do diff de `tests/test_forge.py`, o `selar` das voltas, é ajuste de apoio). Critério → teste → resultado:

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3 review: só config local e worktree recusam; a global do usuário (filter.lfs) não (S1) | test_config_global_do_usuario_com_filter_nao_recusa_o_clone | escopo global com filter e fsmonitor, repositório real | passou |
| A3 segurança: status sem escrever o índice nem rodar hook, em `.git/hooks` e em `core.hooksPath` (S3, S4) | test_hook_do_clone_nao_roda_no_status | hook post-index-change real, 2 subtestes | passou |
| A4 segurança: sem busca preguiçosa em partial clone com remoto `ext::` (S8) | test_busca_preguicosa_do_clone_nao_roda_o_remoto | árvore do HEAD ausente, remoto que executa comando | passou |
| S5 e S6: include e `[Filter "Y.z"] Clean` ainda recusam | test_comando_por_include_ou_secao_em_maiuscula_recusa | include.path e nome em maiúscula, repositório real | passou |
| A4 review: HEAD solto não sugere envio | test_commit_local_em_branch_protegida_nao_sugere_envio (4 subtestes) | branch vazia | passou |

- Vermelho (à mão, `scripts/jarvis-forge` de 6e3e4d29 na cópia, testes do head, depois restaurado ao head): `python3 -m unittest test_forge.JarvisForgeVigente` Ran 39, FAILED (failures=16). Caem S1 (`test_config_global_do_usuario_com_filter_nao_recusa_o_clone`), S3 e S4 (`test_hook_do_clone_nao_roda_no_status`, os 2 subtestes), S8 (`test_busca_preguicosa_do_clone_nao_roda_o_remoto`) e os testes de stub que exigem `git_copia`. S5 e S6 passam no script antigo: guardam a recusa que já existia. No head: Ran 39, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-reinicio-sem-envio.json tests/mutantes/v048-reinicio-sem-envio-2.json tests/mutantes/v048-reinicio-sem-envio-3.json tests/mutantes/v048-reinicio-sem-envio-4.json --base 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0` (`base=6e3e4d29cbb8 mb=6e3e4d29cbb8 rev=284bbd43535e`; rodado sozinho, em série com os testes): M1 a M11 e M14 a M27 `morreu`; M12 e M13 `equivalente` (aceitos na 1ª rodada). Saída 0 (aviso "apoio de teste no diff: todos os mutantes entram", pelo merge da develop). M23 morre pelo teste real da config global; M24 a M27 pelo stub.
- O falso estrito dos M24 a M27 não esconde regressão: o stub de `git` só responde pela cópia se a chamada leva as quatro proteções e `GIT_NO_LAZY_FETCH=1`; sem elas o teste cai. Conferi o outro lado à mão, com repositório real: tirar uma camada sozinha não derruba os testes reais (defesa em camadas: `ext::` segue barrado por `protocol.ext.allow=never` e o hook por `--no-optional-locks`, e o inverso); tirar o par lazy+ext derruba o S8 (failures=1) e o par locks+hooksPath derruba S3 e S4 (failures=2). Cada camada isolada é guardada pelo stub; o efeito real, pelo repositório de verdade.
- Linhas de guarda mudadas conferidas contra a lista: escopo da config (M15, M23), `-c core.fsmonitor=false` na função (M17), `GIT_NO_LAZY_FETCH` (M24), `--no-optional-locks` (M25), `core.hooksPath` (M26), `protocol.ext.allow` (M27); os três usos de `git_copia` (rev-list, status, symbolic-ref) ficam sob o mesmo stub. Nenhuma sem mutante.
- (volta 2) ci: 284bbd43535ea5ce1583600d2dc150898b677c75 verde

## Revalidação (volta 3, delta 284bbd43..34679731)
Domínio lido por `forge-check parecer delta`: `scripts/jarvis-forge`, `tests/test_forge.py`, mutante `-4`. Critério → teste → resultado:

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A5 segurança: o status da cópia não desce ao submódulo nem roda o filter da config dele (S9) | test_filter_do_submodulo_nao_roda_no_status | repositório real com submódulo absorvido e filter.z.clean na config dele | passou |

- Vermelho (à mão, `scripts/jarvis-forge` de 284bbd43 na cópia, teste do head, depois restaurado): `test_filter_do_submodulo_nao_roda_no_status` `FAILED (failures=1)`, "o status desceu ao submódulo e rodou o filter dele fora do sandbox". No head: `Ran 1 OK`.
- Pronto, rodado por mim (log próprio, `head=34679731842a9984e0fd7f505ecfd7cbbe981cff rc=0`): `python3 -m unittest tests.test_forge.JarvisForgeVigente` `Ran 40 tests, OK`.
- Mutantes, rodados por mim em série: `bin/forge-mutante tests/mutantes/v048-reinicio-sem-envio.json -2 -3 -4 --base 284bbd43535ea5ce1583600d2dc150898b677c75` (`base=284bbd43535e mb=284bbd43535e rev=34679731842a`): 26 `morreu` (M1 a M11, M14 a M28; M28 em `scripts/jarvis-forge:267`); M12 e M13 `equivalente` (aceitos na 1ª rodada). Saída 0.
- Linha de guarda mudada conferida contra a lista: `--ignore-submodules=all` no status (M28). Nenhuma sem mutante.
- O ajuste do stub de `git` em `tests/test_forge.py` (esperar a nova forma do status) é apoio; M28 morre pelo teste real.
- ci: 34679731842a9984e0fd7f505ecfd7cbbe981cff verde
