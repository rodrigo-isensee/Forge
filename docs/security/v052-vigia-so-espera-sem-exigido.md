---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-espera-sem-exigido
commit: 91ebec1f45831ecd208c103c0d990dc66de21721
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.249 (PR 1780)

Aprovado, sem achados. A mudança tira um verde indevido: o PR que só tem os status de espera, num destino sem check exigido, deixa de sair `fim=verde` e passa a sair com erro depois de 20 leituras.

Gatilhos: CI/CD (leitura do resultado dos checks; `bin/forge-vigiar-ci`).

- ci: 91ebec1f45831ecd208c103c0d990dc66de21721 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O vigia pode dar verde sem conferência do CI por outro caminho?** Este PR não abre nenhum. A condição nova (`bin/forge-vigiar-ci:231`) só acrescenta um caso em que o `veredito` continua esperando. Um check com o nome exato de um status de espera, de qualquer origem, também não dá mais verde sozinho. Os demais nomes são tratados como na develop, e o check exigido continua tendo de estar presente e em sucesso.
2. **Alguma falha ou espera de antes deixou de ser vista?** Nenhuma falha de check do CI: com ele na lista, vermelho, pendente e `fim=espera` saem iguais aos da develop. Muda um caso: o próprio status de espera em falha, sozinho na lista, saía `fim=vermelho` e agora sai `fim=erro`, código 2, depois de 20 leituras. O `espera.yml` só grava `pending` ou `success` (`.github/workflows/espera.yml`), e a saída continua diferente de zero; por isso não é achado.
3. **Nome hostil altera o corpo do PR, a saída ou algum comando?** Não. O diff não lê nome de arquivo, não monta comando e não imprime texto novo; os nomes de check seguem escapados na saída.
4. **Alguma recusa saiu?** Não.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, nenhum check deixou de ser exigido, nenhuma recusa saiu e nenhuma asserção de teste foi retirada. A troca em `tests/mutantes/v048-vigiar-ci-3.json` só acompanha o texto novo da linha, com a mesma guarda e o mesmo teste.

## Provas
- O `veredito` da develop e o do PR, comparados em 200 mil leituras sorteadas (listas vazias, só com status de espera, mistas, nomes parecidos, itens sem nome, com e sem exigido): toda diferença ocorreu em lista só com status de espera, sempre de um resultado final para "segue esperando". Nenhum verde novo.
- O laço completo com o `gh` simulado, 30 leituras iguais por caso, sem exigido: o status de espera sozinho sai com erro e código 2; ao lado de um check vermelho, sai vermelho; ao lado de um pendente, segue esperando.
- `tests.test_vigiar_ci`: 60 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e os testes do diff. Suíte e mutação só no CI. Não verificado: o caso com o GitHub de verdade, porque o `gh` foi simulado.
