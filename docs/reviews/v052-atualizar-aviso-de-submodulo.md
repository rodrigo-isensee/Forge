---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-aviso-de-submodulo
commit: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1787 (E900.329, parecer da E900.353)

## Achados
- A1 (recomendado) bin/forge-atualizar:526 · reproduzido: com a develop local divergente, o commit novo do submódulo só entra na mesclagem do `integrar_develop`, depois do aviso; termina em sucesso (código 0), com o submódulo atrasado e sem aviso. Conferir de novo depois dessa mesclagem.
- A2 (recomendado) bin/forge-atualizar:522 · quem lê a linha é a versão instalada e quem a escreve é o `forge-upgrade` da versão nova: se o texto mudar numa versão futura, as já instaladas deixam de avisar, caladas. Dizer em `avisar_aninhados`, num comentário, que o começo da linha é contrato.

## Parecer
Aprovado, com dois achados recomendados. O `forge atualizar` passa a repetir a linha do aviso que o `forge-upgrade` já escrevia e que ficava escondida. É um comportamento só, em três linhas, e cumpre o pedido da E900.329.

afrouxamento real: não. Comparado com a develop, só há uma linha a mais na tela. Nenhuma conferência, código de saída, pergunta ou caminho de volta mudou; nenhum teste ou mutante saiu.

### As perguntas do brief
**1. O aviso sai em todos os finais de sucesso?** Não em todos. Sempre que o `forge-upgrade` escreve o aviso, ele chega à tela, qualquer que seja o fim: a repetição vem antes da junção com a develop e do doutor. Falta o caso do A1, em que o submódulo só fica atrasado depois, pela mesclagem da develop divergente. Ali o `forge-upgrade` não tinha o que avisar, e a develop de hoje se comporta igual. Por isso é recomendado: o pedido é mostrar o aviso do `forge-upgrade`, e isso está feito.

**2. O acoplamento ao texto está seguro, com teste que cai se ele mudar?** Dentro do repositório, sim. Os testes rodam o `forge-upgrade` de verdade, não um falso, e comparam a linha com o nome do submódulo. Na sonda com o começo da linha trocado só no `forge-upgrade`, a conferência do teste cai. Entre versões, o teste não alcança: é o A2.

### Leitura do código
- Só passa a linha que começa pelo texto do aviso; o resto da saída segue escondido, com teste para isso.
- O nome do submódulo chega já tratado pelo `visivel` do `forge-upgrade`.
- A variável `saida` é lida antes de o doutor a reaproveitar.
- As três guardas têm mutante declarado e teste de comportamento. O changelog e o corpo do PR batem com o diff.

### Provas
- `python3 -m unittest tests.test_atualizar_aviso_de_submodulo` na cópia de revisão: 3 testes, `OK`.
- Duas sondas em repositório de brinquedo: a do A1 e a da pergunta 2.
- A mutação não foi rodada aqui; a lista do diff está verde no CI do commit revisado.
- Checks do commit revisado: concluídos e verdes, fora o que espera os pareceres. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2 verde
