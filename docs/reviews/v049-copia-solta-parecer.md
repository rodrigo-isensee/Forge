---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5090eab749499aba55348d33f9eeb6e49f9d17cc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, o parecer já enviado não segura a cópia terminada (PR 1832, terceira avaliação, E1.4102)

## Parecer
Aprovado, sem achados. Li só o delta desde `abcec2f22aaccb2550cd903562a942e8f48e0619` e, para a pergunta do alcance, o diff de `bin/forge-copia` contra a develop. Quem revisou não escreveu o código.

- ci: 5090eab749499aba55348d33f9eeb6e49f9d17cc verde

**O A2 do parecer anterior fechou.** A cópia fica quando o ambiente define outro lugar para as trocas, com qualquer valor. O enxerto, no lugar padrão ou no indicado pelo ambiente, também a segura. Os dois têm teste do ramo de falha e mutante declarado.

**O PR inteiro, contra a develop, ainda solta algum caso fora da decisão do dono (26/12 12:53)? Não achei nenhum.** Nos casos testados, o que a develop segurava e agora sai é só a cópia com tudo enviado e parecer idêntico ao enviado, comum ou rasa.

**O clone raso com tudo enviado e parecer publicado está dentro da decisão? Sim.** Sem o parecer, a develop já o soltava. O que o segurava era o parecer, e a decisão libera o parecer idêntico ao enviado. Com commit não enviado, ele fica.

**A letra da decisão e a do código.** O rascunho é comparado com qualquer arquivo enviado, não só com pareceres. O corpo do PR diz isso, e nenhum byte se perde. Leio como dentro da decisão, que protege o conteúdo não enviado.

**Sonda própria, só em pasta descartável.** Três programas (develop, head anterior e este), em clone e em worktree, no `varrer --seco` e no `limpar`, sem parecer, com parecer publicado e com rascunho não enviado. Em cada linha da tabela, o resultado foi o mesmo em clone e em worktree e nas duas vias.

| Caso | develop | head anterior | este head |
|---|---|---|---|
| limpa, sem parecer | sai | sai | sai |
| limpa, com parecer publicado | fica | sai | sai |
| limpa, com rascunho não enviado | fica | fica | fica |
| trocas em outro lugar, pelo ambiente (o A2), sem parecer ou com parecer publicado | fica | sai | fica |
| enxerto com o aviso do git desligado, sem parecer | sai | sai | fica |
| o mesmo, com parecer publicado ou rascunho não enviado | fica | sai | fica |
| rasa, tudo enviado, sem parecer | sai | sai | sai |
| rasa, tudo enviado, com parecer publicado | fica | sai | sai |
| rasa, com commit não enviado | fica | fica | fica |

**A lista de formas do corpo do PR está completa?** Sim, para as trocas de histórico do git 2.53.0. Levantei à parte os nomes de variável, configuração e arquivo do programa e não achei forma fora dela. Também testei três variáveis que apontam o git para outra pasta ou outro índice, que não são trocas de histórico: nos casos testados, a cópia ficou nos três programas. Arquivo interno do git adulterado à mão segue fora, e o corpo do PR o diz.

**Leitura do delta.** O PR soma 55 linhas em `bin/forge-copia`, dentro do limite de 150. Todo erro de leitura segura a cópia. O texto do cabeçalho, o motivo impresso, o fragmento e o corpo do PR dizem o mesmo que o código.

**Testes.** Os 20 de `HistoricoTrocado` e `ParecerPublicado` passaram na minha cópia. No CI deste commit passaram a suíte e a mutação das três specs.

**Cópias reais, só com `--seco`.** Às 03:50 de 27/12, em 111 entradas: 4 sairiam com o programa da develop e 31 com este. Nas 27 a mais há 27 pareceres, todos com os mesmos bytes de um arquivo do HEAD da cópia. Nenhuma ficou pelo motivo novo, e nada foi apagado.

**Afrouxamento.** Este review não pede mais nada para o rótulo `afrouxa-regra`, que ainda espera segurança e QA neste head. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.
