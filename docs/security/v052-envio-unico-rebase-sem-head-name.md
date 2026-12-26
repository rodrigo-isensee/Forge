---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rebase-sem-head-name
commit: 6707db3b35a8031e9e0bbee6209923c2f99d3f20
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, PR 1786 (parecer da E900.351)

Gatilhos: controles do Forge (envio de parecer, `R-REVIEW` e `R-VERIFY`)

afrouxamento real: não. Contra a develop, só muda o texto da recusa quando a pasta de rebase não tem `head-name`. A condição que recusa, as seis marcas e os dois pontos em que ela roda são os mesmos.

## Achados

## Sondas

## As perguntas da delegação
1. **A saída sugerida pode apagar trabalho não salvo?** Não vi perda nas sondas. Em rebase real parado em conflito, nos dois modos do git, com o `head-name` retirado, o `rebase --quit` manteve arquivos, índice, arquivo novo e resolução ainda não gravada; os commits originais seguiram na branch. As mudanças que o git tinha guardado antes do rebase (`--autostash`) foram para o `git stash`, com aviso do próprio git. O `--continue`, que o texto anterior sugeria, falha nesse estado.
2. **A decisão de recusar muda em algum caso?** Não. O teste novo (`bin/forge-enviar-pareceres:98-99`) só escolhe o texto, já dentro do ramo que termina em `Recusa` (`:101`). As sondas recusaram com pasta vazia, pasta incompleta, arquivo comum ou link quebrado no lugar da pasta, `head-name` como link quebrado, as duas pastas juntas e worktree. A aplicação de patches parada segue com o texto dela.
3. **Algum dado lido do repositório entra cru na mensagem?** Não. Do `head-name` só se testa a existência; o conteúdo não é lido (sonda com marcador e caractere de controle: nada saiu). O texto é fixo, e o único valor variável é o caminho da raiz, absoluto e com aspas de shell (`:100`), conferido com aspas simples, cifrão, chaves, espaço e ponto e vírgula no nome.
4. **Há afrouxamento real?** Não, como dito acima.

## Provas e ferramentas
- Rodado aqui: `tests/test_pareceres_envio_unico.py` (36 testes, OK) e sondas em repositórios de brinquedo, sem rede.
- Mutação e suíte: só no CI, verdes no head revisado.
- Não verificado: o uso num PR real e versões do git além da 2.53.0.
- Riscos aceitos: nenhum.

- ci: 6707db3b35a8031e9e0bbee6209923c2f99d3f20 verde
