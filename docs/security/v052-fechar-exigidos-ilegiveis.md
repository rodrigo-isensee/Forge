---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-exigidos-ilegiveis
commit: b0e22736d4140699ca39194560a3ceb809e20324
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, leitura dos checks exigidos pelo destino (E900.1614, PR 2075)

O parecer que vale é o da revalidação, no fim. A primeira rodada fica abaixo, com os títulos dos blocos trocados.

# Primeira rodada, no head 074de751c5dfebdfb17ed4d1b50452e2cb64c0fa

**Veredito de então:** aprovado, com três recomendações não exploráveis. **Afrouxamento real: não:** as respostas que hoje seguem já seguiam antes, caladas; agora a falta de permissão avisa e as outras falhas param. Os dois mutantes antigos alterados acompanham as linhas novas e guardam o mesmo comportamento.

CI de então: verde nesse head.

## Achados da primeira rodada
- A1 (recomendado) bin/forge-fechar:1038 · não explorável: resposta vazia ou página cheia do ruleset conta como lida, sem aviso. Só quem administra o repositório cria tantas regras; hoje são 3. Correção: pedir `per_page=100`, falhar com 100 ou mais, como `exigir_protecao` já faz, e exigir uma marca de fim na saída.
- A2 (recomendado) bin/forge-fechar:1018 · não explorável: o erro é julgado por trecho em qualquer posição, e um limite de uso em 403 com outro texto vira falta de permissão. Só o servidor escreve esse texto. Correção: julgar o código no fim da linha do `gh` e parar no 403 que não seja de permissão conhecida.
- A3 (recomendado) bin/forge-fechar:1029 · não explorável: a parada vem depois do envio e da abertura do PR e, num recomeço, depois de ele sair do rascunho, mas a frase só diz que nada foi mesclado. Correção: dizer na frase o PR e, se for o caso, que ele já saiu do rascunho.

## O que foi conferido na primeira rodada
- **Falha de leitura:** rede, recusa do proxy, 401, 429, 451, 5xx, redirecionamento, credencial ausente, corpo cortado, `null`, contexto nulo, vazio ou com caractere de controle param com a causa e sem junção. A leitura que traz um contexto bom e depois um ruim também para, sem aproveitar a parte lida.
- **Quem controla a rede:** sem quebrar o TLS, só consegue derrubar a leitura, e isso para. Quem controla a resposta do servidor já poderia declarar a branch sem regra; o texto do erro não lhe dá nada a mais.
- **Piso:** nenhum ramo tira par de `CHECKS_EXIGIDOS`. Nas sondas em que o fechamento seguiu, os três foram cobrados. Antes da junção, `checks_do_head_verdes` ainda exige verde todo outro check do head; o que escapa a ela é o check exigido que nem chegou a rodar.
- **Terminal:** a causa sai em ASCII imprimível e com até 160 caracteres, e o contexto com caractere de controle é recusado. O código novo não lê nem imprime credencial.
- **Ordem:** a leitura vem antes da espera dos checks e da junção, no fechamento e na promoção.
- **Seguir com aviso sem permissão:** aceitável na proteção clássica, que pede acesso de administração para ser lida. No ruleset, a sugestão foi parar.

# Revalidação, no head b0e22736d4140699ca39194560a3ceb809e20324

**Veredito:** aprovado, sem achado aberto nem novo. **Afrouxamento real: não:** no delta, nenhuma resposta que parava passou a seguir; as que mudaram de lado passaram a parar. Uma só perdeu o aviso, a da proteção clássica sem checks exigidos (`Required status checks not enabled`), em que não há o que cobrar.

Gatilhos: nenhum da lista da R-SEGURANCA; revisão pedida no brief, porque o script decide a junção.

- ci: b0e22736d4140699ca39194560a3ceb809e20324 verde

## Delta lido
Os dois commits depois do head anterior, sem merge no meio: `bin/forge-fechar` (só `ler_contextos` e `ler_exigidos_do_destino`), o fragmento de mudança, as specs de mutação e três arquivos de teste.

## Estado dos achados anteriores
- **A1 fechado:** a leitura pede 100 regras e para com 100 ou mais (`bin/forge-fechar:1053`); provam `test_pagina_cheia_do_ruleset_e_leitura_incompleta` e `test_pagina_quase_cheia_vale`. A marca de fim não foi feita e não faz falta: medido aqui, o `gh` 2.106.0 sai com erro no corpo vazio ou cortado, e o script para. Só o 204 sem corpo sai com sucesso, e essa leitura não o usa.
- **A2 fechado:** a comparação é com a primeira linha de erro do `gh` inteira, mensagem e código. Limite de uso em 403, com qualquer texto, para; provam `test_limite_de_uso_nao_e_falta_de_permissao` e `test_so_a_resposta_inteira_da_protecao_classica_segue`.
- **A3 fechado:** a parada relê o PR e diz se está aberto, em rascunho ou fora dele; se a releitura falha, diz só que ele existe. Prova: `test_a_parada_diz_como_o_pr_ficou`. A releitura é só de leitura e vem depois da decisão de parar.
- **Sugestão do ruleset aceita:** sem permissão para lê-lo, o fechamento para.

## Defeito novo
Nenhum. Onze sondas de texto de erro no limite da comparação, com o `gh` falso do teste: prefixo, espaço ou retorno de carro a mais, outra caixa, mensagem boa só na segunda linha, 403 sem texto, 403 de plano sem o recurso, e no ruleset o texto da branch sem proteção, a falta de permissão e o limite de uso. Dez pararam com 3 leituras e nenhuma junção. A outra, `Not Found` na proteção clássica com uma segunda linha de dica, seguiu com aviso, como o previsto para falta de permissão.

## O `gh` falso e os valores esperados trocados
- **`tests/test_fechar.py`:** segue provando o que provava. A mudança do delta cabe na autorização do dono de 01/01 09:09: recusa o pedido das regras sem `?per_page=100` e separa as duas leituras que passaram a ter o mesmo endereço. A separação é pelo filtro: o que pede `.ruleset_id` é a conferência da proteção antes da junção (`bin/forge-fechar:3327`) e continua a rodar o filtro de verdade. Se ela deixasse de pedi-lo, receberia lista vazia e pararia, e o teste da junção ficaria vermelho.
- **`test_ruleset_ilegivel_nao_acrescenta_e_a_protecao_vale`:** o valor esperado foi de seguir para parar, sem junção. Só aperta.
- **`test_exigido_do_ruleset_de_qualquer_workflow_em_pass_mescla`:** muda só o texto exato do pedido, que acompanha o filtro novo; o resultado esperado é o mesmo.
- **Mutantes antigos:** os dois seguem guardando que a leitura que falha e segue não vira check exigido.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a catraca e as quatro specs de mutação do diff estão verdes; fica pendente só o status que espera o parecer. Aqui rodaram 97 testes, verdes: os de `test_fechar_exigidos_ilegiveis`, `test_fechar_recusa_legivel`, `test_mescla_le_protecoes`, `test_fechar_checks_do_head` e a classe `FecharExigidosDoDestino`. Mutantes: só pelo CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Não verificado: as respostas 403, 401, 429, 5xx e `Required status checks not enabled` do GitHub real; se o texto for outro, o fechamento para. O `gh` real foi medido só contra um servidor local, com credencial falsa. Não rodei varredura de segredo nem análise estática à parte.
