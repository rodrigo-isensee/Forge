### Corrigido
- forge-check entrega --pedido sem entrega conferida aceita o registro de bug do QA (docs/qa/bugs/) pela regra por commit: cada commit que o muda só muda docs/qa/ e traz o parecer de QA com commit: igual a um Revisar-sha selado de QA da branch e do pedido, fora da base e ancestral dele; o Revisar-sha não vira o Desde (v049 E1.2612)
