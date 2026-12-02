---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: 973c61e48f1bf4c61693382e790b4625d6bdb466
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: semáforo de rodada pesada no envio local (O7-SEMAFORO-PESADO PR4, E14.1325, proposta em patch)

Proposta `docs/propostas/v048-semaforo-pre-push.patch` (1 guarda em `.githooks/pre-push`, 6 testes, 5 mutantes M1 a M5). O alvo é arquivo travado: o patch foi aplicado só numa cópia fora do repositório (`git archive 268766ea` + `git apply`, sem erro), nada escrito no travado.

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

## Obrigação → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Envio que roda teste pede a vez antes da rodada, com o evento PreToolUse e o cwd | `test_envio_dirigido_pede_a_vez_antes_do_teste` | ordem semáforo/teste; cwd | passou |
| Nada a rodar não pede | `test_nada_a_rodar_nao_pede_a_vez` | `nada=1` | passou |
| Só parecer não pede | `test_so_parecer_nao_pede_a_vez` | `curta=1` | passou |
| Semáforo que falha não barra | `test_semaforo_que_falha_nao_barra_o_envio` | saída 3 | passou |
| Semáforo ausente não barra | `test_sem_o_semaforo_o_envio_segue` | arquivo ausente | passou |
| Semáforo em symlink não roda | `test_semaforo_link_simbolico_nao_roda` | `-L` | passou |

## Execução (cópia limpa com o patch)
`python3 -m unittest tests.test_pre_push_semaforo -v`: `Ran 6 tests ... OK`.

Vermelho (`bin/forge-testes --vermelho HEAD~1 --modulos test_pre_push_semaforo`): `vermelho: base=082c97710add head=323386d616a3`; 2 provam (asserção: dirigido, semáforo que falha); 4 passam na base (guardas negativas: não pedir, não barrar; a base também não pede, e quem as prova são os mutantes M2, M3, M4; "sem semáforo" é comportamento preservado).

Mutantes (`bin/forge-mutante tests/mutantes/v048-semaforo-pre-push.json`; a linha de guarda mudada tem 3 condições mais o cwd, todas cobertas): M1 morreu (:645), M2 morreu (:645), M3 morreu (:645), M4 morreu (:641), M5 morreu (:643). Nenhum sobrevivente.

## Achados
- A1 (recomendado) tests/test_pre_push_semaforo.py:21 · os testes usam um `hooks/pesado.py` de brinquedo; nada prova que o `pesado.py` real aceita o evento e segura a vez com o dono certo (`pid_da_sessao` usa `getppid` e pula a casca se o comm for sh/bash/dash/zsh; sob `bash .githooks/pre-push` a vez iria ao pai). Não rodei o real (o hook do sandbox barrou o ambiente isolado); só leitura.
