---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-readme-regras-teto
commit: 833ff5656ec28062f211d5e2a49d9d99ee20ec18
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1105, E14.1096)

1ª rodada. Diff lido contra a develop (base 37048f5afe614678505ab0880561267c75048580): `docs/regras/README.md:29`, `tests/config.json:540` e o fragmento `changelog.d/v048-readme-regras-teto.md`.

- ci: 833ff5656ec28062f211d5e2a49d9d99ee20ec18 verde

## Gatilhos
Gatilhos: troca de invariante protegida em `tests/config.json` (regra de controle `R-TETO` citada pelo `R-WIP`), rótulo `afrouxa-regra`.

## Achados

## Sondas

## Detalhe dos achados
Sem achado no diff. O que se julgou:

- **A troca afrouxa algo além do texto velho?** Não. A palavra trocada é a única mudança (`uma por vez` → `pela carga e memória`, em `docs/regras/README.md:29` e no regex de `tests/config.json:540`). O resto do regex continua prendendo `respeitando o R-TETO inteiro`, o teto de agentes e as worktrees com disco livre; a invariante vizinha (`tests/config.json:541`) fica intacta. O controle real não está no texto do índice: é o hook `pesado`, que admite tarefa pesada só com carga e memória livres e espera a vez sem falhar (`hooks/pesado.py:163-173`, `hooks/pesado.py:191-200`, na develop desde #1005 e #1040). O texto novo descreve o que o hook já faz; o velho (serial) já não valia. Nenhum hook, teste nem mapa `regra`/`porque` perde cobertura (`tests/config.json:822` segue amarrando o README ao `R-TETO`).
- **O motivo no corpo do PR está certo?** No essencial, sim: a DECISÃO DO DONO (2026-11-28 07:56) do pedido v048 manda "sem limite fixo de quantidade", espera pela memória e pela carga, nunca falha; o código em vigor segue isso. Imprecisão menor, só no corpo do PR: diz que #1005 e #1040 estão "também rotulados `afrouxa-regra`"; o #1040 tem o rótulo, o #1005 só traz a marca no título, sem rótulo. Não muda o julgamento.
- **Fora do delta (vira cartão, não achado deste PR):** a fonte única `docs/regras/R-TETO.md:16` ainda diz "tarefas pesadas uma de cada vez, em fila" e "A suíte inteira roda uma por vez", presos pelas invariantes `tests/config.json:494-495`. Depois deste merge, o índice diz "pela carga e memória" enquanto a fonte que ele manda respeitar "inteira" diz serial (ADR 0002). Não é explorável (o hook decide a admissão, não o texto), mas um agente que lê só a fonte serializa à toa ou lê contradição. Cartão sugerido ao `tech-lead`: alinhar o texto do `R-TETO` ao semáforo, com a troca das duas invariantes sob `afrouxa-regra` e a decisão do dono citada. O corpo do PR já registra que esse texto é item separado; não achei a etapa dele no pedido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr checks 1105`, `gh pr view`. Sem varredura de segredo (diff só de texto e de um regex; nada a varrer).
