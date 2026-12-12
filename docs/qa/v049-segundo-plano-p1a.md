---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1a
commit: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 (AGENTE-PRESO-ESPERANDO-SHELL, P1a, PR 1402)

Etapa E1.1625, brief v049-qa-engineer-368. Código testado: 2aae2ae3. O head do PR é 99ee4c72, que só soma `docs/reviews/v049-segundo-plano-p1a.md` (`git diff --name-only 2aae2ae3 99ee4c72`). Não havia parecer de QA da branch (primeira rodada, escopo completo).

- ci: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce verde

## Achados

## Critério → teste → resultado
O P1a não tem `CA-n` em `docs/ux`; as obrigações são as do brief 853 (desenho 79, A5, A6, A16, D2) e as guardas pedidas por AR-1 e AR-2.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `backgroundTaskId` lançado recusa (saída 2, `R-TETO`) | `Recusa.test_movido_aos_180s_vivo`, `test_dois_shells`, fixture `recusa-background-lancado` | n/a | passou |
| Leitura do começo, arquivo grande | `Recusa.test_id_no_comeco_de_arquivo_grande` (3 MiB, id na linha 1) | tamanho grande | passou |
| Linha aninhada ou fora da forma não derruba a leitura | `Recusa.test_linha_aninhada_pulada`, `test_linha_fora_da_forma_pulada` | 200.000 níveis, bytes inválidos | passou |
| Entrega normal calada, sem log | `Passa.test_entrega_normal_sem_log`, `test_fora_de_projeto_calado` | fora de projeto | passou |
| Só o campo do Claude Code conta (AR-15) | `Passa.test_so_o_campo_do_claude_code_conta` (8 subcasos) | tipo, sidechain, objeto, id não texto | passou |
| Transcript nas duas formas | `Caminho.test_forma_sessao`, `test_forma_agente` | n/a | passou |
| Caminho fora da forma, id fora da forma, FIFO: dúvida `caminho` ou `leitura` | `Caminho.test_agente_de_outro_id`, `test_forma_agente_fora_do_lugar`, `test_forma_sessao_fora_do_lugar`, `test_agent_id_fora_da_forma`, `test_session_id_fora_da_forma`, `test_so_arquivo_regular` e o teste do atalho simbólico no caminho (3 subcasos) | `fullmatch`, quebra de linha final, `../x` | passou |
| Dúvida grava `segundo_plano: duvida <motivo>` em `.forge/run/erros.log` e libera | `Duvida.test_sem_agent_id`, `test_leitura`, `test_acima_do_teto` (16 MiB e 16 MiB+1), `test_prazo`, `test_forma`, `test_interno`, `test_dentro_do_conjunto` | teto exato e teto+1, motivo do conjunto fechado | passou |
| AR-4: teste não herda o ambiente do CI | `Base.rodar` monta `env` só com PATH, HOME temporário e LANG | n/a | conferido na leitura do teste |
| AR-5: python na forma do hooks.json | o teste roda `python3 -s -E hooks/segundo_plano.py`, igual ao `args` do hooks.json; `-I` quebraria o `import _comum` de todos os hooks | n/a | conferido |
| `test_hooks_json` e fixture com caso que passa e que bloqueia | `tests.test_hooks.Hooks.test_hooks_json`, `test_cada_hook_tem_caso_que_passa_e_que_bloqueia` | hook registrado sem fixture | passou |
| Linha do MAPA roda o teste certo | `tests.test_testes_tocados` | n/a | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_hook_segundo_plano`: 24 testes, OK em 8,4 s.
- `python3 -m unittest tests.test_hooks.Hooks.test_hooks_json tests.test_hooks.Hooks.test_cada_hook_tem_caso_que_passa_e_que_bloqueia`: 2 testes, OK.
- `python3 -m unittest tests.test_testes_tocados`: 222 testes em 138,7 s, OK (skipped=1).
- CI do `commit:`: `gh api .../commits/2aae2ae3.../check-runs` com todos os checks `success` (suíte 1/10 a 10/10, instalação, teto de pulados, catraca), `skipped` só os de push na develop e a cobertura informativa; `bateria (suíte verde, falta parecer)` success. A bateria, `bateria (pareceres)` e a catraca esperam este parecer.

Vermelho antes do verde (`bin/forge-testes --vermelho 711643cdd26e3eb83afe2099520bbad545bb9883 --modulos test_hook_segundo_plano`, rc=0):
```
vermelho: base=711643cdd26e head=99ee4c727cc5 módulos=test_hook_segundo_plano (restrito por --modulos)
contagem: prova (asserção)=24
```
Os 24 testes: `H=ok · B=falha · prova (asserção)`.

Mutantes: `bin/forge-mutante` das três specs recusou pela carga (`load1/nproc 1.00 no teto 0.75`, nada executado), como na review. Rodei à mão (script no scratchpad): cópia da árvore sem `.git`, cada `de` → `para` aplicado com o trecho único conferido (x1), e os testes declarados de cada mutante rodados. Resultado: `23 23`, SP1 a SP23 mortos (rc=1 em cada). `bin/forge-mutante --cobertura --base 711643cd...`: toda condição do diff `coberta` por mutante declarado; só `hooks/segundo_plano.py:118` (entrada do script) `isenta`, com a justificativa da ferramenta (todo teste roda o hook por subprocesso).

`FORA_DO_HOOKS_JSON` (`tests/test_hooks.py`): contém só `segundo_plano`. Confrontei `hooks/*.py` com o `hooks.json`: todo hook com script, fora os auxiliares (`_comum`, `_gh_api`, `_json_raso`), está registrado, menos `segundo_plano`. A constante não esconde hook que devia estar registrado; o `assertFalse(usados & FORA_DO_HOOKS_JSON)` falha no dia em que o P1d registrar o hook sem tirá-lo dela. Fica.

Janela de carga (a rodada não é de velocidade nem E2E; registrada por transparência): `cpu.pressure` inexistente, `cpu.stat` do cgroup. Início `usage_usec 16376698009`; fim `usage_usec 17889590973`, `nr_throttled 37177`, `throttled_usec 1940525728`. A máquina estava no teto (load1/nproc 1.00), por isso o `forge-mutante` recusou e os mutantes foram à mão.

Sem achado e sem bug em `docs/qa/bugs/`. Achados recorrentes (PA-7): AR-4, AR-5, AR-14 e AR-15 conferidos acima; nenhuma classe volta neste diff.
