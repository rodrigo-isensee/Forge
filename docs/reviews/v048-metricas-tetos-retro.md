---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.541, PR 1027, delta da volta 2 até c74e3505)

Revalidação: li só o delta de `forge-check parecer delta docs/reviews/v048-metricas-tetos-retro.md`, intervalo `51ad562d..c74e3505`. No domínio: `bin/forge-ritmo`, `tests/test_ritmo.py`, `tests/mutantes/v048-metricas-tetos-retro-3.json`.

## Verificação
- ci: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9 verde
- Run do CI lido: 46302375853 (bateria, instalação, suíte 1/5 a 5/5, teto de pulados, árvore já provada, catraca e conferência, todos `pass`).
- Testes do diff, rodados à mão: `python3 -m unittest tests.test_ritmo` · 30 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-metricas-tetos-retro-3.json` · M16 a M19 morreram. M17 cai em `bin/forge-ritmo:104`, a recusa por `M^1`, e M18 em `:102`, o merge que contém o commit.
- A4: resolvido. `mensagem_do_merge` (`bin/forge-ritmo:99-107`) percorre `rev-list --first-parent --merges --reverse sha..HEAD`, sem `--ancestry-path`. Usa o primeiro merge que contém `sha` e devolve "" se `sha` já está em `M^1`. É a correção pedida na volta 1.
- S1 e S2 da volta 1 viraram teste: `test_commit_depois_do_que_sobe_o_teto_ainda_acha_o_merge` e `test_ramo_que_mesclou_a_develop_ainda_acha_o_merge`. O merge alheio anterior tem `test_merge_alheio_anterior_nao_da_motivo_ao_commit_do_ramo`.
- Sondas refeitas no head: S3 (sub-ramo mesclado num ramo e depois na develop, com `[afrouxa-regra: w]` no corpo) dá `motivo=afrouxa-regra · feat: sobe sub`, rc=0. Um commit direto na develop seguido de merge com `[afrouxa-regra: z]` dá `sem-motivo · feat: sobe direto`, rc=1: um merge posterior não dá motivo a um commit direto.
- Leitura: a função é pequena e o docstring descreve o comportamento novo. O custo é um `merge-base` por merge até achar o certo, aceitável para a janela de uma retro.

## Parecer
Aprovado. O A4 fecha com testes de comportamento e mutantes que morrem, e não há bloqueante novo no delta.
