---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-exigidos-ilegiveis
commit: b0e22736d4140699ca39194560a3ceb809e20324
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052 · E900.1613 · PR 2075

Rodada 1 (head 074de751), guardada como registro. O veredito vigente está na revalidação, abaixo.

CI da rodada 1: verde em 074de751c5dfebdfb17ed4d1b50452e2cb64c0fa.

O `gh pr checks 2075` lido no head acima saiu verde, sem pendente; os únicos `skipping` são os de push na develop e a cobertura informativa.

Afrouxamento na rodada 1: não. A leitura que falha antes era descartada; agora para, ou avisa e segue com o mesmo conjunto de checks de antes. Nenhum caso que a base recusava passa a ser aceito. Os dois mutantes da spec antiga seguem guardando o mesmo ponto (resposta de leitura que falha não vira exigido), e o `gh` falso mudado passou a responder como o GitHub.

## Achados da rodada 1 (tratados na revalidação)

- A1 (recomendado) bin/forge-fechar:1020 · Proteção clássica sem checks exigidos responde 404 `Required status checks not enabled`, que cai no ramo de falta de permissão: aviso falso de credencial em todo fechamento, com o ruleset lido. Reproduzido com o gh falso; a mensagem do GitHub não foi medida.
- A2 (recomendado) bin/forge-fechar:1029 · No recomeço (base andou na junção), a falha de leitura para com o PR já fora do rascunho pela 1.ª rodada e a frase não o diz. Trava solta, código 1. Reproduzido com o gh falso.
- A3 (recomendado) bin/forge-fechar:1029 · O próximo passo é sempre conferir rede e credencial, também no limite de uso, em `Branch not found` e em resposta fora da forma; o aviso de 403 ou 404 não diz o que fazer a quem não administra o repositório.

## Critério → teste → resultado (rodada 1)

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Branch sem proteção fecha como antes | `test_branch_sem_protecao_segue_sem_aviso` | uma leitura de cada, sem aviso | passou (CI) |
| Ruleset lido é cobrado | `test_falha_passageira_repete_e_segue_com_o_que_leu`, `test_sem_permissao_numa_leitura_a_outra_vale` | check lido ausente não mescla | passou (CI) |
| A recusa diz a causa e o que fazer | `test_falha_de_rede_ou_desconhecida_para_com_a_causa`, `test_falha_sem_texto_para_e_o_diz`, `test_erro_do_servidor_nao_chega_cru` | 3 tentativas, causa vazia, 160 caracteres | passou (CI); ver A3 |
| Falta de permissão avisa e segue | `test_sem_permissao_segue_com_aviso_e_sem_repetir` | 403 e 404 | passou (CI); ver A1 e A3 |
| Promoção igual ao fechamento | `ExigidosIlegiveisNaPromocao` (2 testes) | P6 | passou (CI) |
| Lote igual ao fechamento | sonda S5 e S6 | item com aviso; item que para | passou |
| Recomeço igual ao fechamento | sonda S7 | parada depois do rascunho | para certo; ver A2 |
| A parada não prende a trava | sonda S7 e S8 | repetir o mesmo comando | passou |
| Acessibilidade | n/a (script de terminal, sem tela) | n/a | n/a |

## Sondas da rodada 1

- S1 · proteção clássica, 404 `Required status checks not enabled` · espera: sem aviso · obtido: aviso de credencial, mescla, código 0
- S2 · proteção clássica, 403 com texto de recurso do plano pago · espera: segue · obtido: aviso que atribui à credencial, mescla, código 0
- S3 · ruleset, `gh: HTTP 429` · espera: para · obtido: 3 leituras, código 1, sem mescla
- S4 · ruleset, `gh: HTTP 403` sem mensagem · espera: para · obtido: 3 leituras, código 1, sem mescla
- S5 · lote de 2, 404 `Not Found` na proteção · espera: aviso visível em cada item · obtido: um aviso por item, código 0
- S6 · lote de 2, `gh: HTTP 502` na proteção · espera: lote para sem mesclar · obtido: item 1 parou, 0 merges, código 1
- S7 · base anda na junção e o ruleset falha no recomeço · espera: parada que diz que o PR saiu do rascunho · obtido: código 1, trava solta, sem a frase
- S8 · parada por 502 e o mesmo comando de novo · espera: fecha · obtido: código 0, 1 merge

Os textos de erro de S1 a S4 são dados ao `gh` falso; nenhum deles foi provocado no GitHub.

## Vermelho antes do verde (rodada 1)

Comando: `bin/forge-testes --vermelho d30ecbb7f213d1448442d1803523fe36f4d0e9de --modulos test_fechar_exigidos_ilegiveis,test_fechar_recusa_legivel,test_forge_fechar`, código 0.

```
vermelho: base=d30ecbb7f213 head=074de751c5df módulos=test_fechar_exigidos_ilegiveis,test_fechar_recusa_legivel,test_forge_fechar (restrito por --modulos)
contagem: não prova (passa na base)=88; prova (asserção)=13
```

# Revalidação: 074de751 até b0e22736

Aprovado, com um achado recomendado.

- ci: b0e22736d4140699ca39194560a3ceb809e20324 verde

Lido em `gh pr checks 2075`: 27 `pass`, 5 `skipping` e 1 pendente, `bateria (espera parecer)`, que espera este parecer.

afrouxamento real: não. Contra o head aprovado, o ruleset sem permissão, a página com 100 regras ou mais e a resposta que só contém o trecho conhecido passam a parar. O único caso que ficou mais quieto é a proteção clássica sem checks exigidos: antes avisava e mesclava, agora mescla sem aviso, com o mesmo conjunto de checks. Nenhum caso que parava passa a mesclar.

## Achados

- A4 (recomendado) bin/forge-fechar:1036 · Na proteção clássica, resposta `{}` ou contexto que não é texto para, mas o próximo passo manda conferir rede e credencial, e não a resposta: o erro do jq não diz `fora da forma`. O caso `{}` saiu de `test_resposta_fora_da_forma_para`. Reproduzido com o gh falso.

## Achados da rodada 1: situação

| Achado | Situação | Evidência |
|---|---|---|
| A1 (médio) | fechado | linha própria para `Required status checks not enabled`; `test_sem_protecao_ou_sem_checks_exigidos_segue_sem_aviso`; sonda S9 |
| A2 (baixo) | fechado | a parada relê o PR e diz se está fora do rascunho, em rascunho ou só que existe; `test_a_parada_diz_como_o_pr_ficou` |
| A3 (baixo) | fechado no que foi apontado | próximo passo por causa (limite de uso, branch inexistente, credencial, resposta fora da forma) e aviso que diz a quem pedir; sobra o caso de A4 |

O que sobra (A4) não mescla PR que devia parar: nos dois casos o fechamento para, sem merge, e só a orientação é imprecisa.

## Defeito novo trazido pelo conserto

Nenhum além de A4. A parada nova do ruleset sem permissão e a do plano sem o recurso estão declaradas no corpo do PR.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem proteção ou sem checks exigidos, segue calado | `test_sem_protecao_ou_sem_checks_exigidos_segue_sem_aviso` | as duas respostas | passou |
| Ruleset ilegível para | `test_sem_permissao_no_ruleset_para`, `test_ruleset_ilegivel_nao_acrescenta_e_a_protecao_vale` | 403 e 404 | passou |
| Só a resposta inteira segue | `test_so_a_resposta_inteira_da_protecao_classica_segue` | prefixo a mais, código trocado | passou |
| Lista incompleta para | `test_pagina_cheia_do_ruleset_e_leitura_incompleta`, `test_pagina_quase_cheia_vale` | 100 e 99 regras | passou |
| A parada diz o estado do PR e o próximo passo | `test_a_parada_diz_como_o_pr_ficou`, `test_limite_de_uso_nao_e_falta_de_permissao`, `test_branch_que_nao_existe_para` | aberto, rascunho, fechado, releitura que falha | passou; ver A4 |
| Promoção igual ao fechamento | `ExigidosIlegiveisNaPromocao` (2 testes) | P6 | passou |
| Acessibilidade | n/a (script de terminal, sem tela) | n/a | n/a |

## Testes antigos mudados

- `tests/test_forge_fechar.py`: `test_ruleset_ilegivel_nao_acrescenta_e_a_protecao_vale` inverteu o esperado, de seguir para parar. Conferido: só aperta. O nome ficou o de antes e já não descreve o esperado; o comentário no teste explica.
- `tests/test_forge_fechar.py`: o `setUp` cria o ruleset vazio, e o caminho e o filtro esperados acompanham o script.
- `tests/test_fechar.py`: só o `gh` falso. A linha 132 separa pelo filtro pedido as duas leituras de mesmo endereço, e o ramo das regras passa a exigir a página de 100.

## Sondas

- S9 · proteção clássica, 404 `Required status checks not enabled` · espera: segue calado · obtido: código 0, 1 merge, sem aviso
- S10 · ruleset, 403 de plano sem o recurso · espera: para · obtido: 3 leituras, código 1, sem mescla
- S11 · proteção clássica, 403 de plano sem o recurso · espera: para · obtido: 3 leituras, código 1, sem mescla
- S12 · proteção clássica, corpo `{}` · espera: para e manda conferir a resposta · obtido: para, manda conferir rede e credencial
- S13 · proteção clássica, contexto numérico · espera: para e manda conferir a resposta · obtido: para, manda conferir rede e credencial
- S14 · ruleset, corpo que não é JSON · espera: para · obtido: 3 leituras, código 1, sem mescla
- S15 · proteção clássica, outra linha sem `gh:` antes do 404 `Not Found` · espera: aviso e segue · obtido: aviso, código 0, 1 merge
- S16 · proteção clássica, duas linhas `gh:` ou linha com CR · espera: para · obtido: código 1, sem mescla

## Medido no GitHub, só leitura

Com o `gh` real e os filtros do script, na develop, homolog e main deste repositório: o ruleset foi lido (os três checks) e a proteção clássica respondeu 404 `Branch not protected`. O caso comum segue calado.

## Vermelho antes do verde

Comando: `bin/forge-testes --vermelho 074de751c5dfebdfb17ed4d1b50452e2cb64c0fa --modulos test_fechar_exigidos_ilegiveis,test_forge_fechar`, código 0.

```
vermelho: base=074de751c5df head=b0e22736d414 módulos=test_fechar_exigidos_ilegiveis,test_forge_fechar (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-exigidos-ilegiveis.md
contagem: não prova (passa na base)=61; prova (asserção)=30
```

Os 30 que provam: 17 de `test_fechar_exigidos_ilegiveis` e 13 de `test_forge_fechar`.

## Mutação

Vale o CI: os quatro checks `mutação (specs do diff)` passaram no run do head, com 44 mutantes mortos no log (36 nas três specs do pedido e 8 em `v0474-merge-checks-2.json`), nenhum sobrevivente. O log mostra a base 7835ebbd6a145c1593ebcd3af8b795a42c6c515e e a revisão de merge do PR.

`bin/forge-mutante --cobertura --base 074de751c5dfebdfb17ed4d1b50452e2cb64c0fa`: nenhuma condição mudada sem mutante; as linhas de texto sem mutante são uma declaração de variáveis e a frase da parada pela trava.

## Não verificado

- A suíte inteira e `test_fechar` não rodaram à mão; valem pelo CI do head.
- Respostas reais de 401, 403, 429, 5xx, de limite de uso, de plano sem o recurso e de `Required status checks not enabled`.
- Execução sem root: a rodada local foi como root.
