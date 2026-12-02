---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: semáforo de rodada pesada no envio local (O7-SEMAFORO-PESADO PR4, E14.1325, proposta em patch)

Proposta `docs/propostas/v048-semaforo-pre-push.patch` (1 guarda em `.githooks/pre-push`, 6 testes, 5 mutantes M1 a M5). O alvo é arquivo travado: o patch foi aplicado só numa cópia fora do repositório (`git archive 268766ea` + `git apply`, sem erro), nada escrito no travado.

- CI da época: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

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

## Revalidação da volta 1 (head fd3ebc14; só o delta, patch aplicado em cópia fora do repositório)
Delta lido por `forge-check parecer delta`: o `.githooks/pre-push` ganha o pulo no sandbox (pasta da máquina não gravável), o teto de espera (`FORGE_SEMAFORO_ESPERA_S`) e o `parar` que mata o semáforo; 3 testes novos e os mutantes M6 a M8. Patch aplicado sobre `268766ea` (`git archive` + `git apply`, sem erro); nada escrito no arquivo travado.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| No sandbox (pasta da máquina só leitura) o semáforo não roda e não suja o envio | `test_pasta_da_maquina_nao_gravavel_pula_sem_erro` | `mkdir` e `-w` falham | passou; M6 morreu |
| A espera do semáforo tem teto; vencido, encerra e o envio segue | `test_semaforo_que_passa_do_teto_e_encerrado_e_o_envio_segue` | teto de 1 s | passou; M7 morreu |
| Parar o hook (TERM) encerra o semáforo e reprova o envio | `test_parar_o_hook_encerra_o_semaforo` | rc 1, pid morto | passou; M8 morreu |

- `python3 -m unittest tests.test_pre_push_semaforo -v`: `Ran 9 tests ... OK` (6 antigos mais 3 novos).
- Vermelho (os 3 novos contra o hook da base `268766ea`, sem a proposta): `FAIL` em `passa_do_teto` e em `parar_o_hook`; `pasta_da_maquina_nao_gravavel` passa na base (guarda negativa: a base nem chama o semáforo), e quem a prova é o M6.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-semaforo-pre-push.json`, `rev=0a956d90fbc1`): M1 a M5 morreram (:664, :664, :664, :648, :652), M6 morreu (:650), M7 morreu (:656, erro do teste sob o mutante: sem teto o semáforo dorme e o teste estoura), M8 morreu (:622, erro). Nenhum sobrevivente; cada linha de guarda nova (pulo, teto, `parar`) tem mutante.
- Prova com o `hooks/pesado.py` real (fecha o A1 anterior): num repositório descartável com `hooks/` e `bin/` reais e manifesto do Forge, o hook rodou como `pre-push` direto e como `bash .githooks/pre-push`; nas duas formas `.forge/run/pesado.json` grava `pid` igual ao do hook (18 e 280 nas rodadas) com o comando `.githooks/pre-push --suite`, a pasta da máquina registra a vez do projeto, e o teste dirigido rodou depois. O `inicio` sai `null` (o `/proc/self/stat` não confere no sandbox desta sessão; a vez segue com o pid certo). `FORGE_SEMAFORO_ESPERA_S` inválido (`abc`, `1+`, vazio, `-5`): o envio segue com rc 0.
- Sem bloqueio: o teste de parar deixa `ResourceWarning` (pipes do `Popen` não fechados); cosmético.

## Revalidação do head a8476ae5 (E14.1379; só o delta: o dono aplicou o patch aprovado)
- Delta (`forge-check parecer delta`, `fd3ebc14..a8476ae5`): `.githooks/pre-push`, `changelog.d/v048-semaforo-pre-push.md`, `tests/mutantes/v048-semaforo-pre-push.json`, `tests/test_pre_push_semaforo.py`; nada mais fora dos pareceres em `docs/`.
- Patch `docs/propostas/v048-semaforo-pre-push.patch` aplicado sobre `268766ea` (`git archive` + `git apply`, sem erro): os 4 arquivos saem byte a byte iguais (`cmp`) aos do commit do dono; numstat 29, 2, 86 e 189 linhas, só acréscimos, igual ao aprovado.
- `python3 -m unittest tests.test_pre_push_semaforo`: `Ran 9 tests ... OK` no head. Mutantes e vermelho da volta 1 valem, pois o conteúdo é idêntico ao que os gerou.
- CI da época: sem PR (a suíte inteira fica para o CI do PR; não afirmo CI verde).

## Revalidação do head f0f238ab (E14.1406; só o delta: conserto do CI, E14.1394)
- Delta (`forge-check parecer delta`, `a8476ae5..f0f238ab`): `bin/forge-testes` (1 linha no MAPA: `hooks/pesado.py` liga `RODAM_OS_HOOKS`, `test_pre_push_semaforo` e `test_pesado_fila`) e `tests/test_pre_push_semaforo.py` (`AMBIENTE = sem_manutencao(curto.AMBIENTE)`, pelo ponto único `tests/ambiente_git.py`). O `.githooks/pre-push` não mudou (`git diff --stat a8476ae5 f0f238ab -- .githooks` vazio), então mutantes e vermelho anteriores valem.
- Os dois módulos do mapa existem (`tests/test_pesado_fila.py`, `tests/test_pre_push_semaforo.py`); `sem_manutencao` existe e junta as chaves `GIT_CONFIG_*` do chamador sem perder nenhuma.
- `python3 -I tests/test_pre_push_semaforo.py` no head: `Ran 9 tests ... OK`.
- ci: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f verde
- Leitura do CI (`gh pr checks melhoria/v048-semaforo-pre-push`: suítes 1/10 a 10/10, `bateria`, `catraca`, teto de pulados e instalação `pass`; o run 46909421529 é do mesmo sha; `skipping` só nos jobs de push na develop). As suítes 5/10 e 7/10 que falhavam passam.
- Sem achado.
