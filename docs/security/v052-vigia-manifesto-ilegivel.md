---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-ilegivel
commit: a35a556272ccda51f74eff77e47ea2c5dcc6afc7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.297 (PR 1792)

Aprovado, com uma recomendação que não segura o merge. O manifesto de plugin que não se lê como objeto JSON passa a dar erro, em vez de vigia sem o piso. Nenhum resultado que não era verde virou verde.

Gatilhos: CI/CD (leitura do resultado dos checks exigidos; `bin/forge-vigiar-ci`).

- ci: a35a556272ccda51f74eff77e47ea2c5dcc6afc7 verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:174 · não explorável: atalho quebrado no lugar do manifesto (ou da pasta dele) conta como manifesto ausente e segue sem o piso, igual à develop; a docstring diz que o manifesto que existe e não se lê é dúvida. Correção: no ausente, conferir se há atalho no caminho.

## Sondas

## Respostas às perguntas
1. **Sobra manifesto que ainda dê verde sem o piso?** Sobram dois grupos, os dois iguais à develop:
   - Atalho quebrado: é o A1.
   - Objeto JSON válido sem o nome do Forge (sem nome, nome nulo ou outro nome): a cópia não se identifica como o Forge, e o piso vazio é o comportamento definido para outro plugin. Não é achado.

   Vazio, só espaços, truncado, com marcas de conflito, lista, nulo, texto, codificação errada, pasta no lugar do arquivo e atalho em laço saem com erro e código 2 (`bin/forge-vigiar-ci:176-179`). A leitura negada também é dúvida, provada pelo teste com a falha forjada.
2. **O erro novo silencia um vermelho?** Não silencia, mas toma o lugar dele. Com o manifesto ilegível e o PR aberto, a saída é `fim=erro` com código 2 e a causa escrita, antes de olhar os checks (`bin/forge-vigiar-ci:282-287`). O nome do check reprovado e o aviso de conflito não aparecem nessa rodada, só depois de corrigir o manifesto. O código continua diferente de zero e nunca é lido como verde. PR mesclado ou fechado segue com a saída de antes.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Comparado com a develop, o vigia só ficou mais exigente. O piso, os exigidos lidos do destino e o veredito não mudaram, e nenhuma asserção de teste saiu. O mutante trocado em `tests/mutantes/v052-vigia-piso-do-forge.json` acompanha a linha que mudou e guarda a mesma regra.

## Provas
- Comparação da versão da develop com a do PR em repositórios de brinquedo, com a leitura do PR simulada: 23 formas de manifesto por 8 estados de PR, 184 pares. Houve 78 diferenças, todas para `fim=erro` com código 2, em 13 formas ilegíveis com o PR aberto. JSON com aninhamento extremo interrompe o vigia com exceção nas duas versões, sem verde.
- `tests.test_vigiar_ci`: 62 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e os testes do diff. A leitura negada de verdade não foi exercitada, porque o ambiente roda como administrador. Suíte e mutação só no CI.
