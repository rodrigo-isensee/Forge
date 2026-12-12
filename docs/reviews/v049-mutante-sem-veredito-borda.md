---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito-borda
commit: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1627, SIGINT do forge-mutante; PR #1414, E1.1604)

Escopo: `711643cd..57725de7` (Base-sha do brief até o Revisar-sha), um commit (`fix(mutante): o SIGINT para a rodada com motivo e rc 130, sem traceback`), 4 arquivos: `bin/forge-mutante` (+3 −1), `tests/test_forge_mutante.py`, `tests/mutantes/v049-mutante-sem-veredito-borda.json` e o fragmento `changelog.d/v049-mutante-sem-veredito-borda.md`. Primeira revisão da branch; `forge-check parecer delta` sem parecer anterior.

Verificado nesta revisão:
- Entregar do brief 855 contra o commit: correção do primeiro caso que aborta (o SIGINT com traceback), teste vermelho antes, mutante por guarda, fragmento do changelog; os quatro arquivos da lista e nada fora dela. Tamanho: 3 linhas de código, um comportamento (H1).
- Lógica (`bin/forge-mutante:1568-1575`): o `KeyboardInterrupt` vira `SystemExit(128 + SIGINT)` antes do ramo do sinal já existente (E1.1282), que imprime a linha `sem veredito` com o motivo; `raise erro` relança o convertido, e para os outros erros relança o mesmo objeto (o `ArvoreMudou`, o `RuntimeError`/`OSError` e o `SystemExit` do SIGTERM/SIGHUP seguem pelos mesmos `except` de fora). Nada que hoje recusa passa a passar (R-DECISAO): o SIGINT antes saía 2 sem veredito e agora sai 130 sem veredito; nenhuma saída 0 nova.
- Teste novo, vermelho na base: numa cópia da árvore do head com `git show 711643cd:bin/forge-mutante` no lugar do script (sem checkout), o subteste `[SIGINT]` falha em `assertNotIn("Traceback", erros)` com o `KeyboardInterrupt` de `as_completed`; no head, o teste passa (3 subtestes, 2,0 s). O `preexec_fn` que devolve o SIGINT padrão ao filho cobre o caso de quem roda a suíte em segundo plano com o SIGINT ignorado.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-mutante-sem-veredito-borda.json` rodou nesta revisão (o semáforo saiu 3 no sandbox e a medida de carga deu folga): `M1 · morreu · bin/forge-mutante:1568`, `M2 · morreu · bin/forge-mutante:1575`, rc 0. Uma linha de guarda mudada por mutante; o teste declarado é de comportamento (subprocesso com `-I`), não lê a fonte.
- O caso do prazo sem motivo (MUTANTE-PRAZO-SEM-MOTIVO) está em `kanban/ideias.md` da pasta de controle, fora do PR.
- Corpo do #1414: objetivo, critério de reversão, o que não foi verificado (a rodada de mutação que o autor não conseguiu, agora feita acima) e `## Sem teste` vazio.
- Suíte: não rerrodada (`R-REVIEW`); vale o CI do #1414 no head, linha abaixo.

## Parecer
Aprovado. A correção é mínima, fica no ramo do sinal que já existia, não afrouxa recusa nenhuma, e o teste novo falha na base e passa no head; os dois mutantes declarados morrem pela ferramenta.
- CI lido em `gh pr checks 1414` no 57725de7 (run 49015341657): todos os jobs `pass`, fora os `skipping` de push na develop e a `bateria (espera parecer)` pendente, que espera este parecer.
- ci: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3 verde
