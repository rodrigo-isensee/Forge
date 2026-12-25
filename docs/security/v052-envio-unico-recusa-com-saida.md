---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-recusa-com-saida
commit: 032fa9acd517cf80630c77f10d580a2ae9482ddd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, PR 1772 (parecer da E900.267)

Gatilhos: controles do Forge (envio de parecer, `R-REVIEW` e `R-VERIFY`)

afrouxamento real: não. Contra a develop, só muda o texto da recusa por operação do git em curso. A condição que recusa, as seis marcas e os dois pontos em que ela roda são os mesmos.

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:31 · não explorável: com `CHERRY_PICK_HEAD` ou `REVERT_HEAD` e `sequencer` juntos, o `--quit` também esquece os commits que faltavam, e o texto não diz isso (o da linha 38 diz). Os commits seguem na origem. Correção: dizer que os que faltam não entram.

## Sondas

## As perguntas da delegação
1. **Alguma recusa saiu ou ficou mais fraca?** Não. `achadas` passou de lista a dicionário, com o mesmo teste de existência por marca (`bin/forge-enviar-pareceres:92-93`), e toda marca achada ainda termina em `Recusa` (`:98`). As seis marcas têm texto em `SAIDA`, então nenhuma cai em erro de chave. A leitura que falha segue recusando (`:90-91`). As chamadas em `:103` e `:124` não mudaram.
2. **O comando sugerido pode fazer perder trabalho?** Não vi perda de conteúdo nas sondas. O `--quit` do cherry-pick e do revert manteve arquivos, índice e commits, inclusive com conflito ainda aberto e arquivo novo; seguido do `git restore --staged` que a recusa do índice sugere, os arquivos também ficaram. O `--continue` do merge e do rebase gravou o que estava resolvido, e o da aplicação de patches gravou o primeiro e parou no segundo, sem apagar nada. O que o `--quit` descarta é o estado da operação: a marca e a lista do que faltava (A1). O texto anterior sugeria abortar, que desfaz a resolução; o novo é mais seguro.
3. **Nome de pasta ou de branch entra sem tratamento?** Branch não entra. A pasta entra absoluta e com aspas de shell (`:97`). Nas sondas, nomes com aspas simples, cifrão, crase, chaves, espaço e quebra de linha voltaram iguais ao serem lidos como argumento, e chaves no nome não são reinterpretadas pelo `format`. Caractere de controle no nome sai cru no terminal, mas a pasta é a que a própria pessoa indicou: sem ganho para terceiro, não é achado.
4. **Há afrouxamento real?** Não, como dito acima.

## Detalhe do achado
- **A1:** severidade informativa, esforço P, dono: o autor do comando. É clareza do aviso, não perda de conteúdo nem furo de controle; por isso não bloqueia.

## Provas e ferramentas
- Rodado aqui: `tests/test_pareceres_envio_unico.py` (34 testes, OK) e sondas em repositórios de brinquedo, sem rede: cherry-pick de um e de três commits, revert, merge, os dois modos de rebase, aplicação de patches, sequência sozinha e cherry-pick parado dentro de um rebase, este com um comando por vez até sobrar só o rebase.
- Mutação e suíte: só no CI, verdes no head revisado.
- Não verificado: o uso num PR real e versões do git além da 2.53.0.
- Riscos aceitos: nenhum.

- ci: 032fa9acd517cf80630c77f10d580a2ae9482ddd verde
