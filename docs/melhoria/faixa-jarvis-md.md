# Faixa agents/jarvis.md: conferência dos cartões (v048 E14.342)

Conferida em 2026-11-29 contra a `develop` em `31ddb406` (`git log --grep`, `gh pr list --state all --search` e o texto de `agents/jarvis.md`).

| Fila | Cartão | Estado | Prova |
|---|---|---|---|
| 1/3 | JARVIS-DESCRICAO-E-ROTULO | entregue | #972, merge `03eeb589` (2026-11-29 08:31 UTC): "não implementa código", descrição de PR e rótulo pelo Jarvis |
| 2/3 | JARVIS-CONFERE-CHECKS-15MIN | entregue | #972, merge `03eeb589`: passo 6 de `agents/jarvis.md`, "**Checks em 15 min:**" (invariante em `tests/config.json`) |
| 3/3 | SEGURANCA-RECOMENDADO-NAO-EXPLORAVEL | feito nesta branch | passo 6 de `agents/jarvis.md`: "o de segurança volta (o não explorável pelo revisor sem outra volta vira cartão)"; teste `test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` |

## Fora desta faixa
O cartão 3 também toca `skills/briefs-e-conferencia/autor-ate-o-merge.md` (a linha da recomendação de segurança na volta) e `R-SEGURANCA` (`docs/regras/R-SEGURANCA.md:17`); o E13.39 citava ainda `agents/security-engineer.md` e os `_modelo.md` de `docs/security`. Esses textos são de outras faixas e seguem com a regra antiga até lá: cartão SEGURANCA-RECOMENDADO-ALINHAR-FONTES (review A2 do #1010), para alinhar `R-SEGURANCA`, o `autor-ate-o-merge.md` e o `agents/security-engineer.md` ao passo 6, aberto pelo Jarvis depois do merge.

Decisão de origem: DECISÃO DO DONO (2026-11-28 11:47), item C, gravada em `docs/pedidos/v0481.md`.
