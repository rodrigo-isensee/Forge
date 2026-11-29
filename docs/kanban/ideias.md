# Lista de ideias

Regra (ordem do dono, 29/11 15:20): recomendado de review ou QA que não é defeito nem segurança entra aqui, não no quadro (`KANBAN.md`). Sai para o quadro só quando o dono ou o agile-coach puxa o item, anotando na tabela "Puxados" a data e quem puxou. Defeito, segurança, ordem e decisão do dono continuam indo direto ao quadro. Na dúvida, o cartão fica no quadro.

Cada item é a linha do cartão como estava no quadro (mesmo ID e mesmo texto).

| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |
|---|---|---|---|---|---|---|
| BRIEF-CI-VERMELHO-FORMA | O brief de portão fixa a linha do CI como exatamente "- ci: <sha40> verde" e não dá a forma para CI vermelho; o revisor foge do texto selado (E14.363 no #1009). Aceitar verde|vermelho na linha ci: ou mandar devolver sem parecer | docs/pedidos/v048.md | forge:tech-lead | 2026-11-29 | 2026-11-29T08:47:58-03:00 | origem: Melhoria vista da E14.363 |
| ESPERA-AMARELA-RECOMENDADOS | Review do #948: A1 docs/protecao-de-branch.md:29 (suíte vermelha com parecer ausente aparece como bateria (espera parecer) vermelha, outro nome); A2 evento edited mantém o vermelho do título até o rótulo; e o atalho CI-ATALHO-COMMIT-SO-PARECER (.github/workflows/ci.yml:466) aceitar bateria (espera parecer) em success, poupando ~25 min de runner por rodada | docs/pedidos/v048.md | forge:devops-engineer | 2026-11-27 | 2026-11-27T19:48-0300 | prioridade média; depois do #948 · aguardando o dono: proposta de limpeza de 28/11 (JUNTAR em BATERIA-PARECERES-ESPERA-AMARELA) · arquivos: .github/workflows/ci.yml, docs/protecao-de-branch.md · faixa: .github/workflows/ci.yml (fila 2/2) · outra faixa: docs/protecao-de-branch.md |

## Puxados para o quadro

| ID | Data | Quem puxou |
|---|---|---|
