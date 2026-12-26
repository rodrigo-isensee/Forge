---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 7f6500b01200dd08f52510ed7db6584cc682dafd
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 4
data: 2026-12-26
---
# QA: v049, salvar e desfazer com o git protegido (PR 1826, E1.4046)

Aprovado. A1, A2, A3 e A5 da rodada anterior (E1.4035) não se repetem. Projeto sem repositório aninhado salvou e desfez como na develop. Ficam abertos um médio e quatro baixos, sem bloqueio. Delta lido: `1e90805a043f..7f6500b01200`.

- ci: 7f6500b01200dd08f52510ed7db6584cc682dafd verde

## Achados
- A4 (recomendado) bin/forge-desfazer:91 · Só o commit do aninhado mudou, sem `ignore=all`: diz "Pronto" sem guardar nada, o último registro fica inalcançável e `--recuperar` não acha nada. Igual na develop.
- A6 (recomendado) bin/forge-salvar:54 · Aninhado ainda não registrado: o primeiro `salvar` grava o ponteiro sem o aviso em português. A develop faz o mesmo. Trecho sem mudança; não repetido.
- A7 (recomendado) bin/forge-salvar:135 · Envio recusado pelo servidor, na segunda tentativa: diz "rede ou permissão" e mostra a saída crua do git. Igual na develop. Trecho sem mudança; não repetido.
- A8 (recomendado) bin/forge-desfazer:91 · Commit do aninhado já preparado e outro arquivo mudado: diz "Pronto", mas o aninhado segue preparado e o próximo `desfazer` repete sem guardar nada. A develop o tira do preparado e também não passa daí.
- A9 (recomendado) bin/forge-salvar:29 · `.gitmodules` quebrado, sem aninhado: `salvar` e `desfazer` agora mostram "fatal: bad config line" em inglês, e seguem com o mesmo resultado da develop.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nada novo | CT-01 | vazio; preparado e desfeito; `ignore=all` só com ponteiro | passou (A3 resolvido) |
| mudança comum | CT-02 | nome com espaço; arquivo novo | passou |
| repositório aninhado | CT-03 | `ignore=all` no `.gitmodules`, e na config da cópia; ponteiro preparado; nomes com acento, parênteses e colchetes | passou, com A4 e A8 |
| último registro vazio | CT-04 | registro sem arquivo | passou |
| envio recusado | CT-05 | servidor recusa e depois aceita | passou, igual à develop |
| parar no meio | CT-06 | gancho recusa; guardar e recuperar | passou: nada se perdeu |
| mensagens para quem não programa | CT-07 | aviso com locale C e C.UTF-8 | passou (A5 resolvido), com A9 |

## Cenários e resultado real
Repositórios de brinquedo com remoto local, git 2.53.0, mesmo roteiro na develop (`e7d5f2d2b`) e no código do PR.

Repetição dos defeitos:

| Achado | Antes (`1e90805a0`) | Agora |
|---|---|---|
| A1: `ignore=all`, commit no aninhado, registro no topo | "Pronto" sem desfazer | desfaz o registro, como na develop (também com `ignore` na config da cópia e com outro arquivo mudado) |
| A2: aninhado, arquivo preparado e voltado | rc=1, "No valid patches" | rc=0, "Pronto" e como recuperar, como na develop |
| A3: `ignore=all`, só o commit do aninhado | registrava e enviava | "Não há nada novo para salvar", como na develop |
| A5: nome da pasta no aviso | escapado para o shell | como a pessoa o vê, com C e C.UTF-8 |

Projeto sem aninhado, saída comparada linha a linha:

| Cenário | Resultado contra a develop |
|---|---|
| sem mudança; mudança comum salva e desfeita | igual |
| guardar e recuperar com apagado, renomeado, novo, ignorado e pasta que vira arquivo | igual |
| preparado e desfeito, no `desfazer` | igual |
| preparado e desfeito, no `salvar` | develop falha com rc=1; PR diz "nada novo" |
| último registro vazio | develop falha no revert; PR recusa com explicação |
| envio recusado; gancho recusa o commit; salvar na `main` | igual |
| projeto sem registro nem remoto; arquivo de segredo | igual |
| modo de execução, atalho e nome com quebra de linha | igual |
| `.gitmodules` vazio com `diff.ignoreSubmodules=all` global | igual |
| `GIT_CONFIG_COUNT` já definido no ambiente | igual |
| `.gitmodules` quebrado | mesmo resultado, com linhas "fatal" a mais (A9) |

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos test_salvar_desfazer`, rc=0 nas duas bases, 62 testes, todos com `H=ok`. O head `e256864a1cff` difere do revisado só pelos pareceres de review e segurança.

Sobre o código da rodada anterior (o delta):

```
vermelho: base=1e90805a043f head=e256864a1cff módulos=test_salvar_desfazer (restrito por --modulos)
revertidos à base: bin/forge-desfazer, bin/forge-salvar, changelog.d/v049-salvar-desfazer-git-protegido.md, docs/qa/v049-salvar-desfazer-git-protegido.md, docs/reviews/v049-salvar-desfazer-git-protegido.md, docs/security/v049-salvar-desfazer-git-protegido.md
contagem: não prova (passa na base)=56; prova (asserção)=6
DesfazerProtegido.test_aninhado_ignorado_pelo_projeto_nao_segura_o_ultimo_registro · H=ok · B=falha
DesfazerProtegido.test_falha_real_ao_guardar_e_dita · H=ok · B=falha
DesfazerProtegido.test_guarda_o_novo_preparado_e_apagado_e_o_tirado_do_preparado · H=ok · B=falha
DesfazerProtegido.test_guarda_sem_nada_a_gravar_nao_abre_o_aninhado · H=ok · B=falha
SalvarProtegido.test_aninhado_ignorado_pelo_projeto_nao_e_novidade · H=ok · B=falha
SalvarProtegido.test_aviso_mostra_o_nome_da_pasta_como_a_pessoa_o_ve · H=ok · B=falha
```

Sobre a base do PR:

```
vermelho: base=e7d5f2d2bc35 head=e256864a1cff módulos=test_salvar_desfazer (restrito por --modulos)
contagem: não prova (passa na base)=42; prova (asserção)=20
```

Carga (cgroup; `cpu.pressure` ausente), antes da primeira e depois da última rodada: `usage_usec` 123354457705 e 124135682780; `throttled_usec` ao fim 50413298642.

## Mutação
Pela mutação do CI (brief: máquina carregada). Os quatro jobs das specs estão verdes no head revisado. Os logs lidos são os do run de `e256864a1cff` (merge `d801f7366`, base `91917c8cd`), mesmo código: os 30 mutantes das quatro specs `tests/mutantes/v049-salvar-desfazer-git-protegido*.json` com `morreu`, nenhum sobrevivente.

`bin/forge-mutante --cobertura --base e7d5f2d2bc35807db5c8f721c2b83a694889bce7`, rc=0: nenhuma condição sem mutante; duas linhas "texto sem mutante" em `bin/forge-salvar` (54 e 72), que não decidem nada.

## Não verificado
git diferente do 2.53.0; suíte completa local (vale a do CI, verde no head revisado); tempo com milhares de arquivos.
