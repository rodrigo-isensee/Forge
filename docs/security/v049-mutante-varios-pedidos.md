---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-varios-pedidos
commit: a314af89ddccc0363c2180478d913eea5d2931ef
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PR 1366, E1.1218, revalidação da volta 1)

- ci: a314af89ddccc0363c2180478d913eea5d2931ef verde

Gatilhos: controle do Forge (bin/forge-mutante, prova de mutação que o `forge-check entrega --mutantes` lê), afrouxa-regra (retira a recusa de pedidos diferentes).

## Delta lido
`forge-check parecer delta` sobre b2c24cd9..a314af89: nenhum arquivo do domínio mudou (bin/forge-mutante idêntico; a linha 1450, o `max`, segue a mesma). Fora do domínio, lidos por serem a correção do A1: tests/test_forge_mutante.py:692-703 (teste novo, sobrevivente no 1.º pedido) e tests/mutantes/v049-mutante-varios-pedidos.json (M3, o `max` trocado pelo `[...][-1]`; M4, agrupamento por arquivo em vez de pedido). A rodada anterior fica no git (commit 02f440a6).

## Achados anteriores
- A1 (recomendado) bin/forge-mutante:1450: corrigido. A minha sonda (a mesma troca da rodada anterior) aplicada numa cópia descartável do head: o teste novo falha com `AssertionError: 0 != 1 : o rc combina todas as rodadas, não só a última`; no head ele passa. O M3 da spec tem `de`/`para` iguais à sonda e morre no log do autor (`head=a314af89...`, `pedido=v049-mutante-varios-pedidos ... spec=723a302b...` = sha256 da spec no head, `M3 · morreu · bin/forge-mutante:1450`, `M4 · morreu · bin/forge-mutante:1449`, última linha `rc=0`). O agrupamento (M4) ganha mutante também, o que cobre a outra metade da combinação.

Nada novo no delta: só teste e spec, sem caminho de execução, segredo ou configuração.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura estática, os dois testes de Execucao no head e a sonda em cópia descartável em /tmp/claude-0; suíte inteira pelo CI do sha a314af89 (check-runs do próprio sha, todos verdes fora a `catraca`, que espera o rótulo `afrouxa-regra`).
