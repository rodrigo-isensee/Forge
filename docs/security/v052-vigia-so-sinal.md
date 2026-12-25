---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-sinal
commit: 00e5d456cbc24d7462a3d835c0101e20eecb520c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.202 (PR 1762)

Aprovado, sem achados. A mudança só troca por erro a espera sem fim do PR que tem apenas os status de espera. Não cria saída verde e não muda o que é exigido.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: 00e5d456cbc24d7462a3d835c0101e20eecb520c verde

## Achados

## Sondas

## Respostas às perguntas
1. **O vigia pode agora dar verde, ou desistir cedo, onde antes esperava com razão?** Verde, não: a conta alterada só produz `fim=erro`, com código 2 (`bin/forge-vigiar-ci:280-283`). Ele desiste antes num caso só: 20 leituras seguidas em que o PR aberto não tem nenhum check além dos status de espera. Um check do CI presente, em qualquer estado, zera a conta. O status de espera só é gravado depois que uma rodada do CI ou da Catraca termina no mesmo head (`.github/workflows/espera.yml:21-24`), então o normal é ele aparecer ao lado dos checks dela.
2. **Algum check real cai em `SINAIS`?** Não. O conjunto tem dois nomes, `bateria (espera parecer)` e `catraca (espera rótulo)`, lidos do `espera.yml` (`bin/forge-vigiar-ci:54`). Nenhum job dos workflows usa esses nomes, e os agregadores em espera têm outros (`.github/workflows/espera.yml:56-57`). A comparação é pelo nome exato: nome parecido, ou item sem nome, continua contando como check.
3. **O `veredito` segue o mesmo?** Sim. A função não foi tocada, e as duas versões deram o mesmo resultado em 100 mil leituras simuladas.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, nenhum check deixa de ser exigido, nenhuma recusa saiu e nenhuma asserção de teste foi retirada. As duas trocas na spec de mutação anterior só acompanham o texto novo da linha, com as mesmas guardas e os mesmos testes.

## Provas
- Comparação da versão da develop com a do PR em 20 mil sequências sorteadas de 70 ou mais leituras, com o `gh` simulado: listas vazias, só com status de espera, mistas, nomes parecidos, itens sem nome, conclusões variadas e PR mesclado. Toda diferença foi o erro novo, com código 2, depois de 20 leituras seguidas sem check do CI. Nenhuma saída passou a ser verde.
- Com 500 leituras iguais de um status de espera ao lado de um check pendente, e outras 500 ao lado de um check verde com o exigido ausente, as duas versões seguem esperando.
- `tests.test_vigiar_ci`: 58 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e os testes do diff. Suíte e mutação só no CI.
