---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-submodulo
commit: 68dbd6be5fcf735611fe2e10e46d078715824d16
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, limpeza que guarda a cópia com submódulo (E900.204, PR 1764)

## Achados
- A1 (recomendado) bin/forge-copia:1195 · "confira o submódulo e apague à mão" não diz o que conferir. Sugestão: citar mudança, stash e commit só local dentro dele, e que na worktree a administração também precisa sair.
- A2 (recomendado) bin/forge-copia:66 · o cabeçalho descreve cada regra do limpar e do varrer, e a COPIA-SUBMODULO-NO-INDICE só está na docstring da `sujeira`. Sugestão: uma frase dela ao lado da COPIA-MARCA-NO-INDICE.
- A3 (recomendado) bin/forge-fechar:1206 · worktree com submódulo que o `limpar` deixa: a pendência impressa manda rodar o mesmo `forge-copia limpar`, que recusa de novo (visto por leitura). Sugestão: imprimir o passo que resolve.
- A4 (recomendado) bin/forge-copia:1696 · a busca do gitlink no índice está escrita duas vezes, na `conferida` e na `sujeira` (linha 1193). Sugestão: uma função só, com o motivo que cada uma dá hoje.
- A5 (recomendado) bin/forge-copia:1162 · o critério de reversão do PR manda reverter o conserto se o disco encher, o que volta a apagar a cópia sem conferir o submódulo. Sugestão: trocar por conferir dentro dele ou apagar à mão depois de conferir.

## Sondas

## Parecer
**Aprovado.** O código faz o que a etapa pede, num comportamento só: 10 adições e 1 remoção em `bin/forge-copia`. Os cinco achados são de mensagem, documentação e duplicação; nenhum devolve o item.

**Afrouxamento real: não.** Contra a develop `6f4aec9951e982d312a8a2ec26bcead26eb21f50`, a `sujeira` só ganha dois motivos para a cópia ficar; nenhum motivo anterior saiu nem mudou de ordem.

1. **A regra vale no `limpar` e no `varrer`?** Sim. Os dois passam pelo `avaliar`, que chama a `sujeira` (`bin/forge-copia:1253`), e o `limpar` a repete logo antes de apagar (`bin/forge-copia:1271`). O `limpar --seco` usa o mesmo `avaliar`. O `--entregues` não chega à guarda nova: vai pela `conferida`, que já recusava. Os testes cobrem o `varrer --seco`, o `varrer --apagar` e o `limpar`, em clone e worktree. O motivo é claro, e a leitura que falha tem motivo próprio; o próximo passo existe, mas é curto (A1), e o fechamento repete um comando que recusa (A3).
2. **O `if not sombra:` se justifica?** Sim. O único chamador com `sombra=True` é a `conferida` (`bin/forge-copia:1698`), que faz a mesma leitura três linhas antes e recusa nos dois casos. Sem a condição, o resultado seria o mesmo, com uma leitura repetida do índice por conferência e um ramo que nunca recusa ali. Tirar a condição também seria correto, com uma guarda a menos; não peço a troca. O que vale simplificar é a busca repetida (A4). A posição, depois da marca no índice, mantém o motivo mais específico.
3. **Cada guarda tem mutante que morre?** Sim. Conferi a lista contra o diff: são três linhas de guarda, `bin/forge-copia:1189` (a condição sem a sombra), `:1191` (a leitura que falha) e `:1193` (o gitlink), e a `--cobertura` aponta as mesmas três, cada uma com o seu mutante em `tests/mutantes/v052-limpar-submodulo.json`. Cada um muda o comportamento: inverte a condição ou desliga a recusa, e a cópia sairia. O job `mutação (specs do diff)` dessa spec passou no head. O `-z` não é guarda, e tem teste próprio: o nome de arquivo com quebra de linha que imita o gitlink.
4. **O corpo do PR e o changelog batem com o diff?** Sim: o que cada modo fazia antes, as três guardas, a contagem de linhas e o custo aceito conferem, e o que não foi verificado está declarado. O changelog não ensina a apagar nada. No corpo do PR, só o critério de reversão pede ajuste (A5).

## O que rodou
- `python3 -m unittest tests.test_forge_copia_varrer.Submodulo tests.test_forge_copia_varrer.MarcaNoIndice`: 14 testes, verdes.
- `forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50`: três condições, três cobertas.
- A suíte inteira e a mutação não rodaram aqui: vale o CI do head.

- ci: 68dbd6be5fcf735611fe2e10e46d078715824d16 verde
