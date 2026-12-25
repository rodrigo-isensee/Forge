---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro-2
commit: f0df83159c510e5d1d4d69c88c179fabe4fbf5c6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 3
bugs_baixos: 1
data: 2026-12-25
---
# QA: v049, os comandos de atualizar deixam os submódulos como estão (PR 1756, E1.3969)

**Veredito:** aprovado, com quatro recomendados. Nas sondas, nenhum arquivo, commit de submódulo ou branch da pessoa se perdeu.

afrouxamento real: não. Comparado com a develop, o `forge voltar-versao` passa a concluir quando a única pendência é o submódulo registrado em outro commit, e não toca na pasta dele. Mudança dentro dele, mudança fora dele e arquivo novo seguem recusados. Nenhum teste saiu.

Nenhum dos quatro achados bloqueia: A1 e A4 são iguais na base; A2 é texto de mensagem nova, com saída; A3 é aviso que não chega a quem usa o `forge atualizar`, sem piorar o que a base gravava. Os checkouts esparso e as marcas `skip-worktree` e `assume-unchanged` já estão registrados e não se repetem.

- ci: f0df83159c510e5d1d4d69c88c179fabe4fbf5c6 verde

## Achados
- A1 (recomendado) bin/forge-voltar-versao:129 · com mudança dentro do submódulo, a recusa não diz a pasta; `forge salvar` falha com texto do git e `forge desfazer` diz "Pronto" sem mudar nada, em laço. Igual na base. Médio.
- A2 (recomendado) bin/forge-atualizar:72 · seguir "git add <pasta>" e rodar de novo leva a outra recusa (falta salvar), e "volte a pasta" não diz o comando. Há saída: a 2.ª mensagem oferece `forge salvar`, que funciona. Baixo.
- A3 (recomendado) bin/forge-atualizar:508 · o `forge atualizar` não mostra o aviso de submódulo em outro commit do forge-upgrade; a cópia fica com `M sub` e um `forge salvar` grava o commit antigo na branch da atualização. Na base também grava. Médio.
- A4 (recomendado) bin/forge-voltar-versao:67 · parada depois de criar a branch da volta: após salvar ou desfazer, só "já existe: veja se ela já faz o que você quer", sem próximo passo; após desfazer, a branch está vazia. Igual na base. Médio.

## Perguntas do brief
1. **Submódulo em outro commit e com mudança não salva: conclui? perde algo?** Nada se perde. Com mudança não salva, dentro ou fora do submódulo, `atualizar` e `voltar-versao` recusam sem mudar arquivo, branch ou o commit do submódulo. Só com o submódulo em outro commit na cópia: o `voltar-versao` conclui (a base recusava) e o `atualizar` recusa e explica. Com commits diferentes entre as branches, `atualizar` e `voltar-versao` concluem.
2. **Sem submódulo segue como antes?** Sim: atualizar, voltar sem mesclar, voltar já mesclado e recusa por pendência deram o mesmo resultado no head e na base.
3. **As recusas dizem o que fazer a quem não programa?** Em parte: A1, A2 e A4. Falha de leitura do git para sem mudar nada.
4. **Interrompida no meio, dá para sair?** A medida da interrupção é a do parecer de segurança e não foi refeita. Testei só a saída do caso que recusa: nada se perde, mas terminar exige ajuda (A4).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Gravar, trocar de branch, buscar e listar conflito não entram no submódulo | `test_atualizar_grava_git_neutro` | config que manda descer | passou |
| `voltar-versao` conclui só com o commit do submódulo pendente | sonda CT-05, classe `Voltar` | outra pendência junto | passou |
| Qualquer outra mudança segue recusada | sondas CT-01, CT-06 e CT-07 | dentro, fora, arquivo novo | passou; texto em A1 |
| Estado ilegível para sem mudar | classe `Voltar` | índice ilegível | passou |
| Registro que falha avisa e mantém o ponto | classe `Voltar` | trava do índice | passou |
| `.forge` ignorada conclui | classe `Voltar` | pasta ignorada | passou |
| `forge-upgrade` avisa o submódulo em outro commit | classe `Gravar` | nome incomum, pasta vazia | passou; pelo `forge atualizar`, A3 |

## Cenários e resultado real
Sondas ponta a ponta em projeto de brinquedo com submódulo, remoto local, terminal simulado e `claude` falso (harness de `tests/test_atualizar.py`). Não há teste novo do QA.

| CT | Cenário | Resultado no head |
|---|---|---|
| CT-01 | outro commit, mudança dentro e arquivo novo fora; `atualizar` | rc=1, nada mudou |
| CT-02 | só outro commit; `atualizar`, `git add`, `atualizar` | rc=1 nas duas, nada mudou (A2); com `forge salvar` depois, rc=0 |
| CT-03 | develop com outro commit do submódulo; `atualizar` e `voltar-versao` | rc=0 e rc=0; cópia limpa ao fim; sem aviso no `atualizar` (A3) |
| CT-04 | o mesmo a partir de outra branch de trabalho | rc=0 e rc=0 |
| CT-05 | mesclada, submódulo em outro commit; `voltar-versao` | rc=0; a pasta do submódulo ficou como estava |
| CT-06 | mesclada, mudança dentro; `voltar`, `salvar`, `desfazer` | recusa em laço, nada se perdeu (A1) |
| CT-07 | mesclada, outro commit mais mudança e arquivo novo fora | rc=1, nada mudou |
| CT-08 | parada com a branch da volta criada; `salvar` ou `desfazer` | `voltar` diz que a branch já existe (A4) |
| CT-09 | sem submódulo, não mesclada e mesclada | igual à base |

Carga do cgroup na repetição das sondas do head (`cpu.stat`; sem `cpu.pressure`): início usage_usec 21529452946, throttled_usec 10984784237; fim usage_usec 21632450576, throttled_usec 11023952928. Os resultados da repetição foram os mesmos.

## Testes, vermelho antes do verde e mutação
- `tests.test_atualizar_grava_git_neutro`: 28 testes, OK. `tests.test_atualizar_git_neutro`: 27 testes, OK.
- Vermelho (os 4 que passam na base guardam o que já era recusado ou preservado):

```
vermelho: base=2ebde302d2ad head=89957bfaf91c módulos=test_atualizar_grava_git_neutro (restrito por --modulos)
contagem: não prova (passa na base)=4; prova (API ausente)=4; prova (asserção)=20
```

- Mutação: não rodada aqui, por ordem; as dez specs do diff passaram no CI do head. `forge-mutante --cobertura --base 2ebde302d` não listou condição sem mutante: as mudadas saem "coberta" (declarado, não provado) e a que mudou de lugar, "isenta", com o motivo.
- CI do head `f0df83159`: 32 checks com sucesso e 5 pulados.
