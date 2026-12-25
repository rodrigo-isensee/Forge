---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-sinal
commit: 00e5d456cbc24d7462a3d835c0101e20eecb520c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1762 (E900.180, parecer da E900.201)

## Parecer
Aprovado, sem achados. Com os agregadores exigidos, como no Forge, o PR aberto só com os status de espera sai `fim=erro` e código 2 na 20.ª leitura seguida. Com um check do CI ao lado, segue esperando. É um comportamento só, numa linha de código.

afrouxamento real: não. Comparado com a develop, só muda um caso que esperava sem fim, e a saída nova é erro, nunca verde. O `veredito`, os exigidos e o teto de 20 leituras são os mesmos, e nenhum teste ou mutante saiu.

### As perguntas do brief
**1. A condição de `vazias` é legível e faz só o que o item pede?** Sim. Ela zera a conta se algum check do rollup tem nome fora de `SINAIS`; senão, soma uma leitura. O nome sai do mesmo par de campos que o `veredito` usa, e `SINAIS` já vinha do `espera.yml`, sem lista nova. A linha é longa, mas cabe no padrão do arquivo.

**2. Cada guarda do diff tem mutante que muda o comportamento e morre?** Sim. A única condição mudada é a da linha 281, e o `forge-mutante --cobertura` a dá como coberta. A mutação das duas listas está verde no CI do commit revisado. O motivo de cada queda na lista nova, pela leitura do teste contra o código trocado:
- **O sinal volta a contar como check:** a conta zera a cada leitura, e o vigia chega à 21.ª, que é verde, em vez do erro na 20.ª.
- **Qualquer lista zera a conta:** cai no mesmo teste, pelo mesmo motivo.
- **Exigir a lista toda sem sinal (`all` no lugar de `any`):** o check pendente ao lado do sinal deixa de contar, e o erro sai na 20.ª leitura em vez do verde na 26.ª.

**3. As duas trocas na lista anterior provam a mesma guarda?** Sim. Só o texto procurado acompanhou a linha nova; a troca aplicada, a guarda e o teste são os mesmos.
- **Conta que não zera:** segue mantendo o valor quando há check, e cai no teste que exige recomeçar a conta.
- **Conta que ignora o check presente:** segue somando sempre, e cai no teste do exigido ausente com outro check na lista.

**4. O corpo do PR e o changelog batem com o diff?** Sim. Os dois descrevem a causa, a saída nova e o que não muda. O corpo diz que os mutantes não foram rodados de novo pelo autor depois da reescrita; o CI os rodou, verdes.

### Provas
- `python3 -m unittest tests.test_vigiar_ci` na cópia de revisão: 58 testes, `OK`.
- Comparação da develop com o head, com o `gh` simulado e os dois agregadores exigidos. Só um sinal, os dois sinais ou o sinal já em success: a develop passa de 200 leituras sem sair; o head sai com erro na 20.ª. Sinal com check pendente, com check verde e exigido ausente, ou com um status de outro nome: as duas seguem esperando.
- Dezenove leituras só com sinal e o CI verde na 20.ª: as duas versões saem verde. Um check no meio recomeça a conta.
- `forge-mutante --conferir`: o trecho de cada lista do diff está no lugar.
- Checks do commit revisado: todos concluídos e verdes. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 00e5d456cbc24d7462a3d835c0101e20eecb520c verde
