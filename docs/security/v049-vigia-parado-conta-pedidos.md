---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: 81760dae3991ae7bf10d7494458e95503f9b60fd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (PR 1607, gargalo no aviso de time parado, E1.3004)

1ª rodada, código 81760dae. Li o diff inteiro contra a develop (5c7addc9): `hooks/vigia.py` (+16 −1), a emenda do item 7 da ADR 0003, o regex de `tests/apoio_time_parado.py`, os dois testes ajustados, a classe `Gargalo` e a spec de mutante. Foco: o `reason` do `Stop` vai ao contexto do modelo; nada de texto livre pode entrar nele. CI do head: suíte (10 partes), baterias, mutação da spec e instalação verdes; só a catraca vermelha, pelos pareceres e pelo rótulo do `afrouxa-regra`. `tests.test_vigia_parado`, `tests.test_hook_vigia` e `tests.test_hook_vigia_f4` nesta cópia: 88 testes, OK.

- ci: 81760dae3991ae7bf10d7494458e95503f9b60fd verde

Afrouxamento real: não. A emenda acrescenta ao `reason` uma parte de vocabulário fechado (`gargalo <papel>: <n> PRs`); nenhuma guarda sai, o teto de 280 e a proibição de texto livre do item 7 ficam. O rótulo `afrouxa-regra` segue do dono (R-CONFORMIDADE), porque o texto da ADR muda.

## Gatilhos
Gatilhos: hook em hooks/ (vigia, saída que entra no contexto do modelo), emenda da ADR 0003 item 7

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que conferi:

- **Sem texto livre no `reason`.** `gargalo` (`hooks/vigia.py:788-798`) só lê a saída de `prs_parados`, que monta `#<n> <papel>` (`:737`) com `papel` já filtrado pela lista positiva `PAPEIS` (`:724`); o corte em `/` dá só autor, integração, review, QA ou segurança, e `<n>` é contagem inteira. O regex do teste (`tests/apoio_time_parado.py`) fecha o papel na mesma lista.
- **Nunca levanta.** `gargalo` roda fora do `calado` (`:852`), mas a entrada é a lista de forma fixa ou `[]`; mesmo assim, `executar` (`hooks/_comum.py`) leva o erro ao erros.log e sai 0 (ADR 0003 item 4).
- **Teto.** Pior caso com preso (os cartões calam quando há agente vivo): 3 PRs de 7 dígitos com `review/QA/segurança`, `e mais 97`, `gargalo review: 100 PRs` e preso com tipo de 24 caracteres e `e mais 99`: 270 caracteres, abaixo dos 280; o preso não é empurrado para fora pelo gargalo. Acima do teto, o laço de `:855` corta a última parte inteira, como antes.
- **Empate.** `max` sobre o dicionário em ordem de inserção dá o papel visto primeiro, o do PR de menor número, como diz a ADR; conferido por sonda (integração e autor com 2 cada: integração).
- Sem rede, sem git novo, sem escrita nova em disco: determinismo do item 2 mantido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código chamado, sonda local sobre a função (scratchpad do revisor), os testes do vigia. Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna); o delta não traz segredo, dependência nem workflow.
