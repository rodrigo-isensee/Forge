---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 3e71d7433b9651f39dc5171bb6771763424d7439
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-29
---
# QA: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, E900.960)

Aprovado, com um achado recomendado.

afrouxamento real: não. Na leitura do remoto, o que a cópia de trabalho define deixa de valer no lugar do que o usuário define, o prazo de cada chamada fica menor, e origin fora da forma, erro ou prazo vencido seguem recusando. A rede passa a ser a do usuário e do ambiente da sessão, a mesma confiança que as outras ferramentas já têm.

- ci: 3e71d7433b9651f39dc5171bb6771763424d7439 verde
<!-- gh pr checks 1986: concluídos e verdes, com as duas specs de mutação do diff; pendentes só os que esperam o parecer e o rótulo. -->

## Achados
- A1 (recomendado) hooks/parecer.py:1058 · a recusa por erro do git na leitura do remoto diz só o código de saída; a develop mostrava a causa dada pelo git (ex.: falta de credencial). O caminho de volta segue na mensagem.

## Teste de negócio
Do A1 (`R-DECISAO`): não; é o texto de recusa de uma ferramenta interna, sem tela de produto, dado pessoal nem regra de cálculo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Promoção honesta por ssh: mesmo código e mesma saída na develop e no head | CT-01 | n/a | passou |
| Promoção honesta por https: mesmo código e mesma saída | CT-02 | usuário com credencial | passou |
| O hook não obedece à config de rede da cópia | CT-03 | config local | passou |
| Prazo por chamada de 8 s para 5 s: remoto lento recusa com motivo e volta | CT-04 | logo abaixo e logo acima do prazo | passou |
| Falta de credencial do usuário recusa | CT-05 | permissão | passou (ver A1) |
| Origin fora do endereço esperado recusa com arquivo e correção | CT-06 | endereço inválido ou de outro repositório | passou |
| Testes novos provam a mudança | CT-07 | n/a | passou |

## Cenários e resultado real
Repositório de brinquedo, `gh` falso e nenhum acesso externo. O hook da develop (`2f3d3289c`) e o do head rodaram sobre o mesmo cenário. O https usou um servidor local com TLS e senha; o ssh, um programa falso que serve o remoto local.

| CT | Cenário | develop | head |
|---|---|---|---|
| CT-01 | promoção honesta, ssh | saída 0, sem texto | saída 0, sem texto |
| CT-02 | promoção honesta, https com credencial do usuário | saída 0, sem texto | saída 0, sem texto |
| CT-03 | programa de ssh ou de envio definido na cópia | roda o programa e recusa | não roda; saída 0 |
| CT-03 | ajudante de credencial definido na cópia, além do usuário | roda o programa; saída 0 | não roda; saída 0 |
| CT-03 | proxy sem resposta definido na cópia | recusa | ignora; saída 0 |
| CT-03 | credencial definida só na cópia | saída 0 | recusa, com aviso que nomeia a chave e diz onde gravá-la |
| CT-04 | ssh com conexão de 3 s e 4,5 s | saída 0 | saída 0 |
| CT-04 | ssh com conexão de 6,5 s | saída 0 | recusa: `não li o remoto (TimeoutExpired); tente de novo` |
| CT-04 | ssh com conexão de 10 s; https com 7 s e 11 s por pedido | recusa | recusa, mesma mensagem |
| CT-04 | https com 2 s por pedido (vários pedidos por leitura) | saída 0 | recusa, mesma mensagem |
| CT-04 | remoto recuperado, mesmo comando | saída 0 | saída 0 |
| CT-05 | https sem credencial | recusa com a causa do git | recusa com `saiu com 128` e o que conferir; sem pergunta no terminal |

A recusa por prazo é a mesma de antes: nomeia o tempo esgotado e manda tentar de novo. O que muda é o limite, que o usuário com remoto lento alcança antes.

- CT-06 e CT-07: `python3 -m unittest -v tests.test_hook_parecer_git_limpo` no head: `Ran 7 tests`, `OK`.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base 2f3d3289c` saiu com 0; a condição nova está declarada em `tests/mutantes/v052-hook-git-limpo.json`. A prova dos mutantes é a do CI, nas duas specs do diff.
- As demais specs que citam `hooks/parecer.py` não perderam trecho com este diff.

Vermelho antes do verde:

```
vermelho: base=2f3d3289cb98 head=3e71d7433b96 módulos=test_hook_parecer_git_limpo (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-git-limpo.md, hooks/parecer.py
tests.test_hook_parecer_git_limpo.ConfigDaCopia.test_https · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.ConfigDaCopia.test_ssh · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.Recusas.test_endereco_fora_da_forma_diz_arquivo_causa_e_correcao · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.Recusas.test_leitura_sem_resposta_ou_com_erro_recusa · H=ok · B=erro · prova (API ausente)
tests.test_hook_parecer_git_limpo.Recusas.test_programa_da_promocao_nao_recebe_git_herdado · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.RedeDosHooks.test_a_busca_acha_as_formas_diretas · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.RedeDosHooks.test_todo_hook_usa_o_git_comum_na_rede · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (API ausente)=1; prova (asserção)=4
```

Os dois que passam na base guardam o que já valia e a própria busca de chamadas de rede.
