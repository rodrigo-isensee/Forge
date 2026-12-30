---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 1989, revalidação do delta (E900.1039)

## Parecer
Aprovado, sem achado novo. Delta lido: `a48734ea3..9dcd55cc6`, no domínio do review (`bin/forge-mutante`, changelog, cinco specs de mutantes e um arquivo de teste).

afrouxamento real: não. A rodada que decide o veredito com `--base` é a da base. A conferência em cópia limpa virou uma rodada própria, depois de todas as outras, e só começa com o código da chamada em 0. Dali o código só fica em 0 ou piora: nenhum caminho dela transforma recusa em aceite.

### O que o brief pediu para conferir
- **A conferência vem por último.** `rodadas` termina as rodadas de todos os pedidos antes da primeira conferência. O que um teste da conferência deixe para trás já não alcança veredito nenhum da rodada principal. A primeira conferência que recusa encerra as demais, com 2.
- **O sobrevivente adia a recusa da conferência.** Com um sobrevivente na chamada, a saída é 1 e a conferência não roda. Não é afrouxamento: 1 já é recusa, é o que a develop também dá, e a linha do mutante diz `falta a conferência em cópia limpa`. Corrigido o sobrevivente, a chamada seguinte recusa com 2. O custo é uma rodada a mais para o autor, só nesse caso.
- **Quem lê a saída.** O log de prova só fecha com o `rc=` da chamada inteira, conferência incluída. A segunda linha de cabeçalho do mesmo pedido traz o mesmo commit e as mesmas specs, e o `forge-check` aceita mais de uma. A prova de entrega segue recusando rodada com `--base`.
- **As specs antigas.** Em `v047-mutante-avisos-2.json` mudou só a função vizinha usada como âncora; em `v049-mutante-varios-pedidos.json`, só o `return` que virou atribuição. As duas trocas desligam a mesma guarda, com os mesmos testes. Nas nove specs do PR, todo trecho a trocar aparece uma única vez no arquivo.
- **As specs do próprio PR.** As guardas novas (ordem entre mutantes, ordem entre pedidos, código preservado, só os cortados, rodada vazia, prova certa) têm mutante e teste de comportamento.
- **Simplicidade.** `principal` recebe a prova a usar e é reaproveitada inteira, com o mesmo tratamento de sinal, limpeza e árvore. `provar` deixou de chamar a conferência.

### O que rodei e o que não rodei
- `python3 -m unittest tests.test_mutante_diz_a_verdade`: 34 testes, OK.
- Nove chamadas próprias com `--base`, na ferramenta da develop e na deste head, com um e dois pedidos. Três com sobrevivente: 1 nas duas. Cinco com mutante que a conferência desmente: 0 na develop, 2 aqui. Uma só com mutantes legítimos: 0 nas duas.
- Suíte e mutação: não rodei aqui; cito os checks do CI no head, verdes, incluídas as nove specs do diff.

- ci: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7 verde
