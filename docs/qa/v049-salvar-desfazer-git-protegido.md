---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 1e90805a043fb556f6d90c4eb2f6de61742a96b3
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 3
bugs_baixos: 3
data: 2026-12-26
---
# QA: v049, salvar e desfazer com o git protegido (PR 1826, E1.4035)

Reprovado por A1 e A2, as duas regressões em projeto com repositório aninhado. Projeto sem aninhado salvou e desfez como na develop nos cenários abaixo.

- ci: 1e90805a043fb556f6d90c4eb2f6de61742a96b3 verde

## Achados
- A1 (bloqueante) bin/forge-desfazer:62 · Aninhado com `ignore=all` e commit novo dentro dele: `desfazer` diz "Pronto", não guarda nada e nunca chega ao último registro; na develop ele é desfeito. `--ignore-submodules=dirty` passa por cima do `ignore=all`.
- A2 (bloqueante) bin/forge-desfazer:71 · Aninhado aberto e arquivo preparado e desfeito: guarda de lado, mas sai com rc=1 e "error: No valid patches in input", sem "Pronto" nem como recuperar; na develop, rc=0. Nada se perde.
- A3 (recomendado) bin/forge-salvar:43 · Com `ignore=all` e só o commit do aninhado mudado, `salvar` registra e envia essa troca; a develop diz "nada novo" (mas também a grava quando há outra mudança).
- A4 (recomendado) bin/forge-desfazer:62 · Só o commit do aninhado mudou: diz "Pronto" sem guardar nada, o último registro fica inalcançável e `--recuperar` traz um guardado antigo. Igual na develop.
- A5 (recomendado) bin/forge-salvar:37 · O aviso mostra o nome da pasta escapado para o shell: `código\ antigo`; sem locale, `$'c\303\263digo antigo'`. Quem não programa não reconhece a pasta.
- A6 (recomendado) bin/forge-salvar:36 · Aninhado ainda não registrado: o primeiro `salvar` grava o ponteiro sem o aviso em português, só com o texto do git em inglês. A develop faz o mesmo.
- A7 (recomendado) bin/forge-salvar:55 · Envio recusado pelo servidor, na segunda tentativa: diz "rede ou permissão" e mostra a saída crua do git. Igual na develop.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nada novo | CT-01 | vazio; preparado e desfeito; só conteúdo do aninhado | salvar passou |
| mudança comum | CT-02 | nome com espaço; arquivo novo | passou |
| repositório aninhado | CT-03 | `ignore=all`, só ponteiro, nome com acento, parênteses, colchetes, `.git` quebrado, listado no gitignore | reprovado (A1, A2) |
| último registro vazio | CT-04 | registro sem arquivo | passou |
| envio recusado | CT-05 | servidor recusa e depois aceita | passou, com A7 |
| parar no meio | CT-06 | gancho recusa; sinal no gancho; envio recusado; A2 | passou: nada se perdeu |
| mensagens para quem não programa | CT-07 | textos novos | parcial (A5) |

## Cenários e resultado real
Repositórios de brinquedo com remoto local, git 2.53.0, cada cenário na develop (`e7d5f2d2b`) e no código do PR.

| Cenário | Develop | PR |
|---|---|---|
| sem mudança | "nada novo" | igual |
| salvar e desfazer mudança comum | registro e revert enviados | igual |
| só conteúdo do aninhado; preparado e desfeito (salvar) | erro rc=1 | "Não há nada novo para salvar." |
| último registro vazio | tenta o revert e falha | recusa com explicação |
| envio recusado ao salvar e ao desfazer | trabalho fica na pasta e sobe depois | igual |
| gancho recusa o commit na branch protegida | arquivos preparados, na branch nova | igual |
| sinal no gancho do commit | arquivos preparados, sem trava deixada | igual |
| guardar e recuperar com apagado, renomeado, pasta que vira arquivo, ignorados | ignorados intactos | igual |
| A1: `ignore=all`, commit no aninhado, outro registro no topo | desfaz o registro | "Pronto", nada guardado, nada desfeito |
| A2: aninhado, `a` alterado, preparado e voltado ao original | rc=0, "Pronto" | rc=1, erro em inglês |

**Passos do A1.** Aninhado registrado como submódulo com `ignore=all` no `.gitmodules`; criar e registrar `b.txt` na branch de trabalho; fazer um commit dentro do aninhado; `forge desfazer` com "sim". Esperado: o registro de `b.txt` é desfeito. Obtido: "Pronto: a pasta voltou ao último ponto salvo", sem material guardado e com o registro intacto.

**Mensagens.** A recusa do registro vazio é clara; como na develop, o `desfazer` não passa desse registro para o anterior. O aviso do aninhado se entende ("não a conferi, não é salvo nem enviado daqui"), com a ressalva de A5. "Nada novo" substitui com vantagem o erro que culpava uma verificação do projeto.

**Parar no meio.** Nenhum trabalho se perdeu: os arquivos ficaram na pasta, preparados ou guardados de lado, e `--recuperar` trouxe o guardado do A2. Não foi testado matar o processo dentro do próprio guardar ou do revert.

## Vermelho antes do verde
`bin/forge-testes --vermelho e7d5f2d2bc35807db5c8f721c2b83a694889bce7 --modulos test_salvar_desfazer`, rc=0. O head `438beca7683b` difere do revisado só pelos pareceres de review e segurança.

```
vermelho: base=e7d5f2d2bc35 head=438beca7683b módulos=test_salvar_desfazer (restrito por --modulos)
revertidos à base: bin/forge-desfazer, bin/forge-salvar, changelog.d/v049-salvar-desfazer-git-protegido.md, docs/reviews/v049-salvar-desfazer-git-protegido.md, docs/security/v049-salvar-desfazer-git-protegido.md
contagem: não prova (passa na base)=40; prova (asserção)=15
```

Os 55 passam no head. Nenhum deles cobre A1 nem pega o código de saída do A2.

Carga (cgroup, 4 CPUs; `cpu.pressure` ausente), início e fim desta rodada: `usage_usec` 96631184614 e 96877062157; `throttled_usec` 38952530967 e 39053976395.

## Mutação
Pela mutação do CI no head revisado (brief: máquina carregada), três specs em `tests/mutantes/v049-salvar-desfazer-git-protegido*.json`, `base=e7d5f2d2bc35807db5c8f721c2b83a694889bce7`: 18 de 18 com `morreu`, nenhum sobrevivente, em `bin/forge-salvar` (linhas 11, 16, 41, 62, 90, 92, 96) e `bin/forge-desfazer` (linhas 10, 15, 62, 64, 70, 85). As linhas de guarda mudadas têm mutante; o aviso do aninhado é mensagem e tem teste.

## Não verificado
git diferente do 2.53.0; suíte completa local (vale a do CI, verde no head revisado).
