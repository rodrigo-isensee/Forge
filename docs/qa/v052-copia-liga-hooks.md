---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-liga-hooks
commit: f648d678aa771649edbef2d14fd972bc2ebd2883
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, a cópia nova de autor nasce com os hooks ligados e o trabalho dela segue salvo (E900.709)

PR 1944, depois da volta 1. Base `369936645a0be5df04d9ceacf4a6b5fd59ad591a`. A cópia nova nasce com os hooks do repositório, o salvamento ao parar um agente grava o trabalho nela sem rodar os hooks, e a saída com a configuração do usuário já ligando os hooks corresponde ao que acontece. O ponto baixo da rodada anterior (E900.697, sobre `fc25ba840f4b4763d5d520184b03622f03bdfb96`, a mensagem da saída) está resolvido. Sem achado.

afrouxamento real: não. A lista do salvamento passa a aceitar um par a mais, `core.hooksPath` com o valor exato `.githooks`, e o git do próprio salvamento anula os hooks por linha de comando: no ensaio, hooks não rastreados escritos na cópia não rodaram. Outros valores, inclusive em duplicata, seguem recusados. A cópia de autor passa a rodar, no commit e no envio, os hooks da própria branch, que é o objetivo do pedido; a cópia de revisão não recebe a ligação.

- ci: f648d678aa771649edbef2d14fd972bc2ebd2883 verde

Lido em `gh pr checks 1944`: suíte (10 partes), mutação da spec do pedido, instalação, verificações longas, teto de pulados e catraca verdes; `bateria (espera parecer)` pendente, à espera do parecer.

## Critério, teste e resultado

O pedido não numera critérios; as linhas são as obrigações do brief. "Ensaio" é a ferramenta e o hook do PR sobre repositórios, `HOME` e registro descartáveis.

| Obrigação | Teste e ensaio | Fronteira protegida | Resultado |
|---|---|---|---|
| Criar a cópia, mudar um arquivo, parar o agente e achar o trabalho no commit de salvamento | `test_trabalho_na_copia_com_hooks_e_gravado_sem_rodar_os_hooks`; ensaio com o conteúdo do próprio repositório: commit com os dois arquivos mudados, linha no `salvar.log`, sem `erros.log` | escopo do brief; nada sai para o remoto | passou |
| O salvamento não roda os hooks da cópia | o mesmo teste; ensaio com cinco hooks marcadores, e o commit comum depois como controle | código escrito pelo agente | passou |
| Antes da volta 1 o salvamento parava | ensaio com o `hooks/` de `fc25ba840f4b4763d5d520184b03622f03bdfb96` sobre a cópia nova: nada salvo, sem aviso | regressão | reproduzido e corrigido |
| Só o par exato é aceito | `test_outro_valor_nas_chaves_novas_segue_recusado`; ensaio com outro caminho, barra no fim, outra caixa, vazio e dois valores nas duas ordens | valor vizinho | passou |
| Saída com o usuário já ligando os hooks | `test_config_do_usuario_que_ja_liga_os_do_repositorio_e_dita`; ensaio com as duas escritas do valor, conferindo se o hook roda no commit, e o salvamento nessa cópia | cópia sem a chave local | passou |
| Demais saídas (ligou, outro valor do usuário, sem a pasta, revisão) | `LigaHooks`; ensaio de cada uma, e o comando do aviso liga os hooks | pasta ausente; valor já definido | passou |
| A limpeza apaga a cópia ligada | `test_clone_que_nasceu_com_os_hooks_ligados_e_apagado` | valor aceito na config local | passou |

Permissões: cobertas pela cópia de revisão. Acessibilidade: `n/a`, ferramenta de linha de comando.

## Execução

`python3 -m unittest tests.test_forge_copia tests.test_salvar_clone_forge_copia`: `Ran 186 tests in 91.582s`, `OK`.

Ensaio: `falhas: 0 []`.

`bin/forge-testes --vermelho 369936645a0be5df04d9ceacf4a6b5fd59ad591a --modulos test_forge_copia,test_salvar_clone_forge_copia`, saída 0; das linhas por teste, ficam as que provam:

```
vermelho: base=369936645a0b head=f648d678aa77 módulos=test_forge_copia,test_salvar_clone_forge_copia (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-liga-hooks.md, docs/adr/0003-hooks-deterministicos-e-silenciosos.md, hooks/salvar.py
mantidos no HEAD: tests/mutantes/v052-copia-liga-hooks.json, tests/test_forge_copia.py, tests/test_salvar_clone_forge_copia.py
tests.test_forge_copia.LigaHooks.test_clone_nasce_com_os_hooks_ligados_e_o_envio_os_roda · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_config_do_usuario_que_ja_liga_os_do_repositorio_e_dita · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_copia_de_revisao_nasce_sem_os_hooks_da_branch · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_githooks_que_nao_e_pasta_nao_liga · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_gravacao_que_falha_avisa_e_a_copia_segue · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_hooks_da_config_do_usuario_nao_sao_trocados · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.LigaHooks.test_sem_a_pasta_no_commit_avisa_e_a_copia_segue · H=ok · B=falha · prova (asserção)
tests.test_salvar_clone_forge_copia.ConfigDoClone.test_clone_do_forge_copia_passa_no_salvar · H=ok · B=falha · prova (asserção)
tests.test_salvar_clone_forge_copia.ConfigDoClone.test_trabalho_na_copia_com_hooks_e_gravado_sem_rodar_os_hooks · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=177; prova (asserção)=9
```

Mutação: não rodou aqui, por ordem do brief; vale o check `mutação (specs do diff)` do CI, verde no commit revisado. `bin/forge-mutante --cobertura --base 369936645a0be5df04d9ceacf4a6b5fd59ad591a` lista as cinco condições novas como cobertas por `tests/mutantes/v052-copia-liga-hooks.json`; o arquivo traz ainda mutantes para a chamada da função e para as duas linhas de `hooks/salvar.py`.

## Limites do que foi visto

- Cópia de revisão com o valor `.githooks` na config do próprio usuário: a saída diz que o `forge-copia` não ligou os hooks, o que é verdade, e não diz que a config do usuário já os roda. O comportamento é o mesmo da base.
- Modo `worktree` não muda com este diff.
