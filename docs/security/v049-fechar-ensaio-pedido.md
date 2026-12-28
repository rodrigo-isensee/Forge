---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: fe2856343fdff33883f947719f64c66b404e3c81
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1906 (revalidação, E1.4316)

Gatilhos: controles do Forge (o script de fechamento)

afrouxamento real: não. A mudança fica dentro da conferência que só o ensaio chama; a rodada real segue igual, e nela os pareceres, o CI e a catraca continuam exigidos. No ensaio, a resposta agora só vale com o código de saída dela. O teste que saiu da lista fixa de `bin/forge-testes` continua no plano do `forge-check` pela detecção automática e segue no do script de fechamento.

- ci: fe2856343fdff33883f947719f64c66b404e3c81 verde

## Resultado
Aprovado, sem achado novo. O A1 da rodada anterior fechou.

## Delta lido
`forge-check parecer delta`, de `126f4b82` a `fe285634`: `bin/forge-fechar`, `bin/forge-testes` e `tests/test_fechar_dryrun_pedido.py`. Li também as duas specs de mutação e o fragmento do changelog, fora do domínio.

## Estado do achado anterior
- A1: corrigido em `bin/forge-fechar:2533-2538`. O ensaio lê só a linha de resposta, desde o começo dela, junto com o código de saída.

| Caso do A1 | Antes | Agora |
|---|---|---|
| Pedido válido cujo critério cita a frase do erro | recusado | aceito |
| Pasta de pedidos recusada pelo `forge-check` | podia passar | recusada, com o motivo dele |

Os dois casos têm teste próprio e guarda nas specs de mutação. Rodei as mesmas 12 entradas na versão anterior e na nova, variando o nome da pasta, o texto do pedido e o código de saída: na nova, as 12 deram o esperado. O `forge-check` escapa ou troca por espaço os caracteres de controle do nome da pasta e do id do pedido (`bin/forge-check:2912`, `bin/forge-check:4917`), então eles não formam uma linha de resposta.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito foi pedido nem usado.
- CI do head `fe285634`, por `gh pr checks 1906`: nenhum check pendente nem vermelho; suíte, instalação, mutação das duas specs e catraca verdes.
- Rodei localmente só `tests/test_fechar_dryrun_pedido.py` (17 testes, OK) e as sondas acima, em repositório temporário e sem rede.
- Não verificado: nenhum ensaio nem fechamento rodou em repositório real com este código.
