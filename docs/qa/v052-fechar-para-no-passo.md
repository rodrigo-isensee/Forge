---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-para-no-passo
commit: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-31
---
# QA: v052 E900.1578 (PR 2068, fechamento para no passo certo)

As três mudanças aparecem para quem usa e os casos vizinhos testados não mudaram. Há um defeito baixo na busca de pareceres, que só gera aviso e não altera o veredito; vira cartão.

- ci: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd verde

Lido em `gh pr checks 2068`: suíte, mutação das specs do diff, instalação, catraca e verificações longas concluídas e verdes; pendentes só os status que esperam parecer.

## Achados

- A1 (recomendado) bin/forge-fechar:3126 · A leitura da correção "no lugar do blob" não recebe --raiz-pedidos: com o pedido só nessa pasta, sai o aviso "parecer conferido sem commit" para linha já corrigida (sondas S2 e S3). Só aviso; rc não muda. Severidade baixa; cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| F5: recusa do P2, real e ensaio, diz o passo P2 | `RecusaDoP2.test_recusa_diz_p2_e_o_que_fazer_na_promocao` | real e ensaio | passou |
| F5: script ausente diz P2 | `RecusaDoP2.test_script_ausente_diz_p2` | arquivo ausente | passou |
| F5: a recusa do 1c segue igual | `RecusaDoP2.test_recusa_do_item_segue_no_1c_com_o_texto_dele` | vizinho | passou |
| F6: arquivo do sistema ignorado não tira o gancho | `GanchoDaMarca.test_arquivo_do_sistema_ignorado_nao_tira_o_gancho`, S6 | `GIT_CONFIG_NOSYSTEM` 1 e true | passou |
| F6: arquivo do sistema lido vale | `GanchoDaMarca.test_arquivo_do_sistema_lido_vale_na_marca`, S5 | variável 0 e ausente | passou |
| F6: segundo arquivo global vale | `GanchoDaMarca.test_segundo_arquivo_global_vale_na_marca`, S9 | XDG e include | passou |
| F7: pedido da --raiz-pedidos vem primeiro | `PedidoNaRaizPedida.test_pedido_da_raiz_pedida_vence_o_da_pasta_de_controle`, S4 | caminho com espaço e relativo | passou, com o achado A1 |
| F7: sem o pedido ali, ordem antiga | `PedidoNaRaizPedida.test_raiz_sem_o_pedido_segue_na_pasta_de_controle` | pasta vazia | passou |

## Sondas

- S1 · correção de blob no pedido da pasta de controle, sem --raiz-pedidos · espera: sem aviso · obtido: sem aviso, no head e na base
- S2 · correção de blob no pedido só da --raiz-pedidos · espera: sem aviso · obtido: head avisa o blob corrigido; na base a busca não lia o pedido
- S3 · como S2, com outro pedido na pasta de controle · espera: sem aviso · obtido: head avisa o blob corrigido
- S4 · --raiz-pedidos relativa · espera: lê o commit citado · obtido: head leu; base não
- S5 · arquivo do sistema com ganchos, sem GIT_CONFIG_NOSYSTEM · espera: gancho roda na marca · obtido: rodou, no head e na base
- S6 · GIT_CONFIG_NOSYSTEM=true e gancho em .git/hooks · espera: gancho roda na marca · obtido: head rodou; base não
- S9 · core.hooksPath por include no arquivo global · espera: gancho roda na marca · obtido: rodou, no head e na base

## Como as sondas rodaram

As sondas rodaram pelas classes do projeto, em repositório descartável, por um módulo temporário na cópia do revisor, apagado depois.

## Não verificado

- `core.hooksPath` vindo de variável de ambiente: o hook da sessão recusou a sonda. Pela leitura do diff, o filtro ignora o escopo `command`, como a leitura anterior ignorava.

## Vermelho antes do verde

```
vermelho: base=bfea412739f0 head=3cdd2ea7cd0c módulos=test_fechar_para_no_passo (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-para-no-passo.md
GanchoDaMarca.test_arquivo_do_sistema_ignorado_nao_tira_o_gancho · H=ok · B=falha · prova
GanchoDaMarca.test_arquivo_do_sistema_lido_vale_na_marca · H=ok · B=ok · não prova (passa na base)
GanchoDaMarca.test_segundo_arquivo_global_vale_na_marca · H=ok · B=falha · prova
PedidoNaRaizPedida.test_pedido_da_raiz_pedida_vence_o_da_pasta_de_controle · H=ok · B=falha · prova
PedidoNaRaizPedida.test_raiz_sem_o_pedido_segue_na_pasta_de_controle · H=ok · B=ok · não prova (passa na base)
RecusaDoP2.test_recusa_diz_p2_e_o_que_fazer_na_promocao · H=ok · B=falha · prova
RecusaDoP2.test_recusa_do_item_segue_no_1c_com_o_texto_dele · H=ok · B=ok · não prova (passa na base)
RecusaDoP2.test_script_ausente_diz_p2 · H=ok · B=falha · prova
contagem: não prova (passa na base)=3; prova (asserção)=5
```

Os três que passam na base guardam casos vizinhos.

## Mutação e paradas

- Mutação: vale o check do CI no mesmo head (três specs do diff verdes). `bin/forge-mutante --cobertura --base bfea412739f0d3b654b58d60b525c01272c4e6d5` não apontou guarda sem mutante; o que sobra sem mutante é texto, declaração e repasse de argumento.
- Nenhuma chamada de parada foi removida no diff. A leitura do pedido na --raiz-pedidos usa a mesma parada das outras pastas quando ele não se lê.
- afrouxamento real: não. Na cópia da marca, o arquivo global XDG passa a valer como o `~/.gitconfig` já valia.
