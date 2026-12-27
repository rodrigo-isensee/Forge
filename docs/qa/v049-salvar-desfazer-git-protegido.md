---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-26
---
# QA: v049, salvar e desfazer com o git protegido (PR 1826, E1.4054)

Aprovado. A4 e A9 da rodada anterior (E1.4046) não se repetem. Sem repositório aninhado, o resultado contra a develop só muda nos dois casos que o PR já pretendia mudar e no caso raro de A10. Ficam três baixos, sem bloqueio. Delta lido: `7f6500b01200..6cdd603667dd`. A6, A7 e A8 foram cortados e estão em ideias; não reabertos.

- ci: 6cdd603667dd6bbd9349cfb9be676cf38e4aec74 verde

## Achados
- A10 (recomendado) bin/forge-desfazer:35 · Chamado por atalho `git -c core.excludesfile=…`, o `desfazer` vê como novo o arquivo ignorado, diz "não guardei nada" (cita repositório à parte que não existe) e não desfaz o último registro. A develop desfaz. Nada se perde.
- A11 (recomendado) bin/forge-desfazer:102 · Só há repositório aninhado não registrado: guarda um registro vazio, diz "Pronto" e a pasta segue lá. Igual na develop.
- A12 (recomendado) changelog.d/v049-salvar-desfazer-git-protegido.md:2 · Falta o ponto entre "segue ignorado" e "A leitura do estado".

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nada novo | CT-01 | vazio; preparado e desfeito | passou |
| mudança comum | CT-02 | nome com espaço; arquivo novo | passou |
| repositório aninhado | CT-03 | só o commit do aninhado; não registrado | passou (A4 resolvido), com A11 |
| último registro vazio | CT-04 | registro sem arquivo | passou |
| envio recusado | CT-05 | servidor recusa e depois aceita | passou, igual à develop |
| parar no meio | CT-06 | gancho recusa; guardar e recuperar | passou |
| mensagens para quem não programa | CT-07 | `.gitmodules` quebrado; leitura do estado falha | passou (A9 resolvido) |
| config do ambiente | CT-08 | `GIT_CONFIG_COUNT` e `GIT_CONFIG_PARAMETERS` | passou, com A10 |

## Cenários e resultado real
Repositórios de brinquedo com remoto local, git 2.53.0, mesmo roteiro na develop (`e7d5f2d2b`), no head anterior (`7f6500b01`) e no revisado.

| Defeito | Antes (`7f6500b01`) | Agora |
|---|---|---|
| A4: só o commit do aninhado mudou | "Pronto" sem guardar nada | rc=1, "não guardei nada, e a pasta segue como estava"; seguindo a instrução (`salvar`, depois `desfazer`), o registro do ponteiro é desfeito |
| A9: `.gitmodules` quebrado, sem aninhado | linhas "fatal: bad config line" | nenhuma linha em inglês; mesmo resultado da develop |

A4: o "Pronto" falso acabou. O registro anterior ao do ponteiro continua exigindo cuidar do repositório à parte, como a mensagem diz.

Leitura do estado que falha (`ignore` sem valor no `.gitmodules`):

| Projeto | develop | PR |
|---|---|---|
| com aninhado | linhas em inglês; `salvar` sai com rc=128 | `salvar` e `desfazer` saem com rc=1, "não consegui conferir o que mudou na pasta", nada muda; o `git status` indicado mostra o motivo |
| sem aninhado | o git lê o estado; salva e desfaz | igual |

Projeto sem aninhado, 15 cenários comparados com a develop (saída, estado e árvore do último registro):

| Cenário | Resultado |
|---|---|
| sem mudança; mudança comum; guardar e recuperar (apagado, renomeado, novo, ignorado, pasta que vira arquivo) | igual |
| preparado e desfeito no `desfazer`; envio recusado; gancho recusa; salvar na `main` | igual |
| sem remoto e arquivo de segredo; modo, atalho e nome com quebra de linha | igual |
| `.gitmodules` vazio com `diff.ignoreSubmodules=all` global; `GIT_CONFIG_COUNT` já definido | igual |
| preparado e desfeito no `salvar` | develop sai com rc=1; PR diz "nada novo" |
| último registro vazio | develop falha no revert; PR recusa com explicação |
| `core.excludesfile` por `GIT_CONFIG_PARAMETERS` | diferente: A10 (com a mesma chave na config, igual) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 7f6500b01200dd08f52510ed7db6584cc682dafd --modulos test_salvar_desfazer`, rc=0, 69 testes, todos com `H=ok`:

```
vermelho: base=7f6500b01200 head=6cdd603667dd módulos=test_salvar_desfazer (restrito por --modulos)
revertidos à base: bin/forge-desfazer, bin/forge-salvar, changelog.d/v049-salvar-desfazer-git-protegido.md, docs/qa/v049-salvar-desfazer-git-protegido.md, docs/reviews/v049-salvar-desfazer-git-protegido.md, docs/security/v049-salvar-desfazer-git-protegido.md
contagem: não prova (passa na base)=60; prova (asserção)=9
DesfazerProtegido.test_falha_ao_ler_o_estado_para_o_comando · H=ok · B=falha
DesfazerProtegido.test_falha_real_ao_guardar_e_dita · H=ok · B=falha
DesfazerProtegido.test_gitmodules_quebrado_sem_linha_do_git · H=ok · B=falha
DesfazerProtegido.test_guarda_sem_nada_a_gravar_nao_abre_o_aninhado · H=ok · B=falha
DesfazerProtegido.test_leitura_do_estado_vale_em_toda_configuracao · H=ok · B=falha
DesfazerProtegido.test_sem_nada_guardado_explica_em_vez_de_dizer_pronto · H=ok · B=falha
SalvarProtegido.test_falha_ao_ler_o_estado_para_o_comando · H=ok · B=falha
SalvarProtegido.test_gitmodules_quebrado_sem_linha_do_git · H=ok · B=falha
SalvarProtegido.test_leitura_do_estado_vale_em_toda_configuracao · H=ok · B=falha
```

Carga (cgroup; `cpu.pressure` ausente), antes e depois da rodada: `usage_usec` 142621490176 e 143290689386; `throttled_usec` 56738931741 e 56962036831.

## Mutação
Pela mutação do CI (brief: máquina carregada), run 52032004099 no head revisado (merge `ec51cc477`, `base=91917c8cd01416cb86b49a5623bd14e5f0d0a895`): 42 mutantes nas seis specs `tests/mutantes/v049-salvar-desfazer-git-protegido*.json`, todos `morreu`, nenhum sobrevivente.

`bin/forge-mutante --cobertura --base e7d5f2d2bc35807db5c8f721c2b83a694889bce7`, rc=0: nenhuma condição sem mutante; duas linhas "texto sem mutante" em `bin/forge-salvar` (56 e 75), que não decidem nada.

## Não verificado
git diferente do 2.53.0; suíte completa local (vale a do CI, verde no head revisado); tempo com milhares de arquivos.
