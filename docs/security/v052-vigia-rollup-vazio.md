---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-rollup-vazio
commit: 5145eeaa503355dcaf0ed212984b70d703289625
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.154 (PR 1754)

Aprovado, sem achados. O teto novo só transforma uma espera sem fim em erro: nunca sai verde e não encurta a espera de check pendente nem de exigido ausente quando há algum check no PR.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: 5145eeaa503355dcaf0ed212984b70d703289625 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O teto novo pode sair verde?** Não. A única saída dele é `fim=erro: nenhum check depois de 20 leituras`, com código 2 (`bin/forge-vigiar-ci:279-282`). O verde continua saindo só do `veredito`, que não decide nada com a lista vazia (`bin/forge-vigiar-ci:229`).
2. **Check pendente e exigido ausente seguem sem teto?** Sim. Qualquer check na lista zera a conta (`bin/forge-vigiar-ci:280`). Com 500 leituras seguidas de um check pendente, e outras 500 de um exigido ausente com outro check presente, a versão da develop e a do PR continuam esperando. A exceção é a lista sem check nenhum: ali o exigido também falta, e é esse o caso que passa a sair com erro.
3. **Alguma guarda ficou mais fraca?** Não. A leitura dos exigidos, o piso, o conflito, o PR fechado e o teto do `mergeable` não mudaram. O filtro dos checks só passou para uma função, com o mesmo texto (`bin/forge-vigiar-ci:206-208`), usada pelo `veredito` e pela conta, que assim não discordam do que é um check.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O vigia para de esperar mais cedo num caso só, e para com erro. Nenhum check deixa de ser exigido, nenhuma recusa saiu e nenhuma asserção de teste foi retirada.

## Provas
- Comparação da versão da develop com a do PR em 20 mil sequências sorteadas de 70 leituras, com o `gh` simulado: listas vazias, ausentes e com itens inválidos, checks pendentes, verdes, vermelhos, pulados e de espera, conflito e PR fechado. Toda diferença foi o erro novo, com código 2, depois de 20 leituras seguidas sem check. Nenhuma saída passou a ser verde.
- `tests.test_vigiar_ci`: 56 testes, `OK`, na cópia de revisão.
- Suíte e mutação da spec deste PR (7 mutantes): verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e os testes do diff. Suíte e mutação só no CI.
