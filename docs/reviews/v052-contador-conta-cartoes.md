---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-contador-conta-cartoes
commit: 7f42e85e39c7726bed863c933337026ea6b9bcec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o contador da versão conta cartões (E900.1158, PR 2012)

## Achados
- A1 (recomendado) bin/forge-fechar:2263 · o `--laco` aceita `--quadro`, mas chama o `--corte` sem repassá-lo; como o N agora vem do quadro, o corte do laço lê sempre o padrão `~/.forge-contrib`. Visto no código, não executado. Sugestão: repassar `--quadro "$quadro"`.

## Sondas

## Parecer
Aprovado, com uma recomendação. O PR faz o que a ordem do dono de 30/12 pede: o N da versão são entregas (cartões em Pronto depois da última marca), não PRs.

- Contagem no quadro real, com a develop em `7c396915357fe4fa278d5a9c1d63d08b3e13b456`: `0.51.4: 0 de 20`. Conferido à mão: a marca entrou às 09:20:23 de 30/12 e o cartão mais recente em Pronto é das 07:52:18 do mesmo dia. A mesma develop tem 10 fragmentos em `changelog.d/`, que era o que a conta antiga lia.
- Cartões fora da conta: o aviso diz 15. Nenhuma data completa da coluna Pronto é posterior à marca, então nenhum deles esconde uma entrega nova.
- Momento da marca: vem do commit que trouxe a versão ao `plugin.json`, na linha principal; versão não encontrada ou data ilegível sai com erro, sem contar todos.
- Formato da linha: é o mesmo que o hook do recibo compara. A saída real, com o sufixo da develop e o aviso junto, casa com a expressão de `hooks/recibo.py:26` e devolve versão, N e teto.
- `bin/forge-fechar` e `docs/fechamento-integrador.md` ficam neste PR. O corte é quem fecha a versão pelo N: deixá-lo para depois manteria o fechamento por PRs, contra a ordem. São 6 linhas novas no script e uma frase no documento. Está certo: usa a primeira linha do contador, para se ele falhar e, sem `KANBAN.md`, não corta e diz por quê.
- Prazo de 06/01: o `--corte` só conhece o teto de cartões. Fechar pela data, com menos de 20, segue sendo ato à parte; não é deste PR.
- O status e os textos que falam em "20 itens integrados" são da etapa seguinte e não bloqueiam.
- Testes: `tests/test_contador_conta_cartoes.py` rodado neste head, 14 testes, OK. Os ajustes em `test_fechar_corte`, `test_fechar_corte_pedido` e `test_hook_recibo` trocam a fonte do N e mantêm as recusas; há caso novo com PRs no teto e cartões abaixo, que não fecha.
- Mutantes: as duas specs do pedido passaram no CI; não foram rodadas à mão.
- Tamanho: 70 linhas novas de código em `bin/`, dentro do teto. Há fragmento em `changelog.d/` e critério de reversão no PR.
- Develop `7c396915357fe4fa278d5a9c1d63d08b3e13b456`: a junção simulada não tem conflito, e o `git patch-id --stable` é o mesmo antes e depois. Trazê-la não muda o patch.

- afrouxamento real: não

Motivo: nenhuma recusa, portão ou parecer exigido sai. Muda a unidade que dispara o corte; a marca segue em rascunho, com os mesmos pareceres e CI, e sem quadro o corte passa a não acontecer.

- ci: 7f42e85e39c7726bed863c933337026ea6b9bcec verde
