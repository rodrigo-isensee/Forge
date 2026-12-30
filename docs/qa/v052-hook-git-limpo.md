---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 12486b4546813f2fef6afb9881c184fc34aae634
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, E900.974, volta 1)

Reprovado, com um bloqueante. As mensagens novas e os casos da segurança passaram; a forma aceita do endereço ainda é mais larga que a leitura do git no ssh.

afrouxamento real: não. Sobre o head anterior e sobre a base, a forma aceita do endereço ficou mais estreita, a conferência passou a valer também com a config do ambiente da sessão e a recusa só ganhou a causa. Prazo, erro e origin fora da forma seguem recusando. O bloqueante já ocorria na base.

## Achados
- A2 (bloqueante) bin/forge_pareceres.py:23 · na forma ssh, com e sem esquema, a parte do usuário aceita formas que o git lê de outro jeito: o hook inteiro aprova o origin e a leitura não fica presa ao repositório esperado. O requisito da etapa pede recusa. Reproduzido; já ocorria na base.

## Detalhe do A2
Severidade média: exige escrita na config da cópia. Correção mínima: nas formas ssh, a parte do usuário aceita só uma lista fechada de caracteres de nome de usuário, com teste de cada forma; as formas legítimas seguem aceitas. O detalhe da sonda foi entregue no relatório. Dono: autor do PR.

A1 da volta anterior: resolvido. A recusa por falta de credencial e a por prazo vencido dizem a causa e o que fazer.

## Teste de negócio
Do A2 (`R-DECISAO`): não; é conferência de uma ferramenta interna, sem tela de produto, dado pessoal nem regra de cálculo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O hook só aceita o endereço exato do repositório | CT-08 | parte do usuário do endereço | falhou (A2) |
| Confere o mesmo endereço que vai usar: casos da segurança | CT-09 | `#` e `?` no https e no ssh; sem os dois-pontos | passou |
| Desvio de endereço na config da cópia e no ambiente da sessão recusa | CT-10 | config local e ambiente | passou |
| Formas legítimas seguem aceitas, em https e ssh | CT-11 | com e sem usuário, com e sem `.git` | passou |
| Falta de credencial recusa e diz a causa | CT-12 | permissão | passou |
| Prazo vencido recusa e diz a causa | CT-13 | logo abaixo e logo acima do prazo | passou |

## Cenários e resultado real
Repositório de brinquedo, `gh` falso, `ssh` falso ou servidor local e nenhum acesso externo. Base `2f3d3289c` e head lado a lado.

| CT | Cenário | base | head |
|---|---|---|---|
| CT-08 | hook inteiro com formas ssh fora do comum na parte do usuário | saída 0 | saída 0, sem recusa |
| CT-09 | https com `#` na parte do usuário | passa pela conferência do origin; falha só na leitura deste cenário | recusa pelo origin |
| CT-09 | ssh com `?` na parte do usuário | saída 0 | recusa pelo origin |
| CT-09 | endereço sem esquema e sem os dois-pontos | passa pela conferência do origin; falha só na leitura deste cenário | recusa pelo origin |
| CT-10 | reescrita de endereço injetada pelo ambiente | saída 0 | recusa pelo origin |
| CT-11 | promoção honesta, ssh e https com credencial do usuário | saída 0 | saída 0 |
| CT-12 | https sem credencial do usuário, e credencial só na cópia | recusa a primeira; saída 0 a segunda | recusa as duas: `falta a credencial do seu usuário, ou o remoto a recusou` e como gravá-la; sem o endereço nem o texto cru do git |
| CT-13 | ssh com conexão de 3 s e 4,5 s | saída 0 | saída 0 |
| CT-13 | ssh com conexão de 6,5 s e 10 s; https com 2 s, 7 s e 11 s por pedido | saída 0 com 6,5 s e com 2 s por pedido; recusa nos demais | recusa: `prazo vencido, sem resposta do git em 5 s` e o que conferir |
| CT-13 | remoto recuperado, mesmo comando | saída 0 | saída 0 |

Leitura das mensagens sem olhar o código: as duas dizem o que faltou, o que fazer e que dá para tentar de novo.

- CT-09 a CT-11 também em `python3 -m unittest tests.test_hook_parecer_git_limpo` no head: `Ran 15 tests`, `OK`.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base 3e71d7433b96` saiu com 0. Os mutantes são os do CI: no `12486b454`, as duas specs deste pedido concluíram com sucesso.
- CI do `12486b454` na hora do parecer: a suíte e parte das verificações ainda na fila, depois de outros envios na branch; por isso sem a linha `ci:`.

Vermelho antes do verde, contra o head da volta anterior:

```
vermelho: base=3e71d7433b96 head=12486b454681 módulos=test_hook_parecer_git_limpo (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-hook-git-limpo.md, docs/qa/v052-hook-git-limpo.md, docs/reviews/v052-hook-git-limpo.md, docs/security/v052-hook-git-limpo.md, hooks/parecer.py
tests.test_hook_parecer_git_limpo.ConfigDaCopia.test_https · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.ConfigDaCopia.test_ssh · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.EnderecoLido.test_ambiente_que_conserta_o_origin_da_copia_nao_basta · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.EnderecoLido.test_desvio_na_config_da_copia · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.EnderecoLido.test_desvio_no_ambiente_da_sessao · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.EnderecoLido.test_forma_que_o_git_le_de_outro_jeito · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.EnderecoLido.test_formas_legitimas_seguem_aceitas · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.Recusas.test_endereco_fora_da_forma_diz_arquivo_causa_e_correcao · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.Recusas.test_erro_do_git_diz_se_falta_credencial · H=ok · B=erro · prova (exceção)
tests.test_hook_parecer_git_limpo.Recusas.test_leitura_que_deu_certo_depois_de_um_erro_registrado_vale · H=ok · B=erro · prova (exceção)
tests.test_hook_parecer_git_limpo.Recusas.test_leitura_sem_resposta_ou_com_erro_recusa · H=ok · B=erro · prova (exceção)
tests.test_hook_parecer_git_limpo.Recusas.test_prazo_vencido_diz_o_limite · H=ok · B=falha · prova (asserção)
tests.test_hook_parecer_git_limpo.Recusas.test_programa_da_promocao_nao_recebe_git_herdado · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.RedeDosHooks.test_a_busca_acha_as_formas_diretas · H=ok · B=ok · não prova (passa na base)
tests.test_hook_parecer_git_limpo.RedeDosHooks.test_todo_hook_usa_o_git_comum_na_rede · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=8; prova (asserção)=4; prova (exceção)=3
```

Os que passam na base guardam o que já valia.
