---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: c0b2b3f697ac788f53f09ec20689dba26f90785b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052 E900.872, a abertura de PR exige o brief selado da branch (revalidação)

## Parecer
Aprovado, sem achado aberto. Delta lido: `04668d840..c0b2b3f69` no domínio do review, 5 arquivos; de código, só `bin/forge-abrir-pr`. A volta fecha o bloqueante da segurança e os dois recomendados deste review, e nada mais mudou.

| Achado da rodada anterior | Situação |
|---|---|
| Segurança A1: a leitura do brief seguia link, não conferia o tipo e não tinha teto | fechado no código: a leitura passa pelo `_ler_regular` do `forge-check`, e a pasta de briefs que é link vira dúvida, que recusa. A palavra final é da segurança |
| Review A1: com dois briefs, a recusa não dizia o caminho que funciona | fechado: quando há mais de um, a mensagem manda selar um que declare todos os arquivos, se o diff soma mais de um |
| Review A2: a recusa por falha de leitura não dizia o que fazer | fechado: toda dúvida termina com "corrija o caminho citado ou restaure o pedido do brief" |

O que a recusa manda fazer, conferido:

- Um brief: a recusa diz qual passar e, com ele, o PR abre (`test_com_brief_selado_recusa_e_diz_qual_e_com_ele_abre`).
- Dois briefs: o texto novo está em `test_o_do_ultimo_selo_vem_primeiro_e_os_outros_sao_citados`. O caminho que ele indica, um brief que declara tudo, foi executado na rodada anterior e abriu o PR; a escolha do brief selado não mudou neste delta. Não o executei de novo neste head.
- Projeto sem briefs: continua abrindo, com o aviso (`test_sem_brief_selado_de_codigo_para_a_branch_abre_com_aviso`, que começa sem a pasta de briefs).

O reuso do `_ler_regular` evita uma segunda leitura segura para manter. O teto dele, 1 MiB, tem folga: o maior brief da pasta real tem 195 KB, e nela não há link nem entrada especial, então a recusa nova não alcança o uso atual.

afrouxamento real: nenhum; o que antes era lido por link, ou travava a ferramenta, agora recusa, e nenhuma conferência saiu. Nos testes e mutantes, a mudança é de alvo: o erro do sistema na leitura ganhou teste próprio porque a pasta no lugar do arquivo passou a ser recusada antes, com outro motivo; as igualdades exatas ficaram, com o texto novo.

- ci: c0b2b3f697ac788f53f09ec20689dba26f90785b verde

Checks lidos com o PR 1974 nesse head: suíte nas 10 partes, mutação das duas specs do item, instalação e catraca passaram; só faltava o parecer. À mão, os dois módulos do item: 93 testes, rc=0.

Não testado: não houve sonda própria nesta rodada, porque o hook de conformidade recusou o comando que a gravava; a prova é a dos testes commitados. Também não testei pasta de briefs sem permissão de acesso no Python 3.12, em que o teste de link pode sair com erro não tratado; pela leitura, nem assim o PR é criado.

## Rodada anterior (E900.863, sobre 04668d840, aprovado)
Sem `--brief`, a branch com brief de código selado é recusada antes das outras conferências, com o caminho do brief a passar; sem brief selado para ela, o PR abre como antes, com o aviso. O código reusa as funções de selo e de cabeçalho do `forge-check` e fica dentro do teto por item.

Os dois recomendados daquela rodada eram de texto de mensagem:

- A1, `bin/forge-abrir-pr:299`: diff que soma dois briefs selados; a recusa mandava passar um, depois o outro, e os dois eram recusados por arquivo fora.
- A2, `bin/forge-abrir-pr:296`: a recusa por falha de leitura dizia o arquivo e o motivo, mas não o remédio.

Projeto que não usa briefs, com o script daquele head num repositório de teste:

| Caso | Resultado |
|---|---|
| sem pasta de controle | abre, só com o aviso |
| pasta de briefs vazia, sem pasta de pedidos | abre, só com o aviso |
| brief de outra branch, sem pasta de pedidos | abre, só com o aviso |
| brief desta branch, sem pasta de pedidos | recusa, com e sem `--brief` |

O último caso só alcança quem escreveu um brief para a própria branch. Recusar ali é o lado seguro: se abrisse, bastaria tirar o pedido do lugar para pular a conferência.

Dois briefs de código na mesma branch, também executado:

- Se um deles cobre o diff inteiro, passar esse funciona, mesmo que não seja o primeiro sugerido.
- Se o diff soma os dois, nenhum dos sugeridos funciona. Com um terceiro brief selado que declara tudo, a recusa passa a sugeri-lo e o PR abre.

O custo é selar mais um brief. Nos briefs dos 3 dias anteriores, 15 de 123 branches não tinham um brief único que cobrisse todos os arquivos declarados. É um teto: compara os textos declarados, não o diff na hora de abrir o PR, e conta palavras soltas da linha como se fossem arquivos.

Afrouxamento naquela rodada: nenhum. CI de 04668d840 verde; à mão, 88 testes, rc=0.
