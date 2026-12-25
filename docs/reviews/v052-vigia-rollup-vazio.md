---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-rollup-vazio
commit: 5145eeaa503355dcaf0ed212984b70d703289625
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1754 (E900.143, parecer da E900.155)

## Achados
- A1 (recomendado) skills/esperar-estado/envio-longo.md:46 · O guia ainda diz que o vigia relê "sem teto" e que rollup vazio é pendente, e a lista de causas do `fim=erro` (linhas 54 e 55) não traz o PR sem check nenhum. Acrescente o teto de 20 leituras seguidas e o que fazer nessa saída.

## Parecer
Aprovado. O PR aberto sem check nenhum sai `fim=erro` e 2 na 20.ª leitura seguida, como a E900.143 pede. É um comportamento só, dentro do teto de tamanho.

afrouxamento real: não. Comparado com a develop, só muda o caso que esperava sem fim, e a saída nova é erro, nunca verde. Nenhum check, teste ou regra sai.

### As perguntas do brief
**1. A conta está no lugar certo, na forma mais simples, e zera com um check qualquer?** Sim.
- **Lugar:** fica no laço do `main`, ao lado da conta do `mergeable`. O `veredito` segue julgando uma leitura só, sem guardar estado.
- **Forma:** um contador, uma constante e a função `checks_do_pr`, que evita que o `veredito` e a conta discordem do que é um check.
- **Zerar:** qualquer objeto no rollup zera a conta, seja pendente, concluído ou não exigido. O teste cobre o pendente e o não exigido, com 19 leituras vazias de cada lado.

**2. Os mutantes caem pelo motivo certo?** Sim. A mutação do CI está verde neste head. O motivo de cada queda saiu da leitura do teste contra o código trocado; não rodei os mutantes à mão.
- **Sem o teto:** o vigia chega à 21.ª leitura, que é verde, e sai 0 em vez de 2.
- **Conta que não zera:** o erro sai logo depois do check do meio, e o teste espera o verde da 40.ª leitura.
- **Teto saindo verde:** o código vira 0, e o teste exige 2 e a linha de erro.
- **Conta que ignora o check presente:** o exigido ausente com outro check na lista sai com erro na 20.ª leitura, e o teste espera o verde da 26.ª.
- **Teto acima do veredito:** o conflito e o PR fechado na 20.ª leitura viram erro.
- **Teto uma leitura antes:** o check que nasce na 20.ª não chega a ser lido.
- **Item que não é objeto:** cai porque o `veredito` quebra ao ler o item, antes de a conta ser usada. A guarda é a mesma para os dois, então a queda vale.

**3. Conflito, PR fechado e check pendente seguem como antes?** Sim. A conta só anda quando o `veredito` não decidiu, então conflito, mesclado e fechado prevalecem até na 20.ª leitura vazia. Check pendente e exigido ausente com algum check na lista zeram a conta e esperam sem teto.

**4. Docstring, corpo do PR e fragmento dizem o que o código faz?** Sim, os três, inclusive que o teto é em leituras e que o tempo cai com `--intervalo` menor (corpo do PR). Fora deles, o guia da skill ficou para trás (A1).

### Provas
- `python3 -m unittest tests.test_vigiar_ci` na cópia de revisão: 56 testes, `OK`.
- As trocas das listas de mutantes anteriores do vigia ainda casam uma única vez com o código, também depois de a leitura do rollup mudar de função.
- `gh pr checks 1754`: tudo verde no head, menos `bateria (espera parecer)`, que espera os pareceres. Os `skipping` são os jobs só do push na develop e a cobertura informativa.

- ci: 5145eeaa503355dcaf0ed212984b70d703289625 verde
