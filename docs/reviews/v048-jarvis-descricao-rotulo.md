---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-jarvis-descricao-rotulo
commit: b731d9784f5dc10fea81dfbdaf31f3a5d89f8534
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (E13.49, PR #972, textos do Jarvis: decisões A e B do dono de 28/11 11:47)

1ª rodada completa no head b731d978, base a1971853. Diff: `agents/jarvis.md`, `skills/briefs-e-conferencia/{SKILL.md,autor-ate-o-merge.md,conferencia-da-entrega.md}`, `tests/config.json`, `changelog.d/v048-jarvis-descricao-rotulo.md`. Só texto e invariantes: sem guarda de código, sem mutante a declarar, teto H1 sem linha de código.

## Achados
- A1 (recomendado) docs/visao-geral.md:88 · A tabela de papéis ainda diz que o Jarvis "não implementa", sem o "código" nem a descrição de PR e o rótulo da decisão B; alinhar no próximo texto de docs.
- A2 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:7 · "Até 15 minutos" não diz o que fazer se o check segue pendente aos 15 min (a bateria passa disso); citar a regra 6 da `esperar-estado` (laço sem teto na sessão principal) até o estado terminal.

## Parecer
Aprovado.

- ci: b731d9784f5dc10fea81dfbdaf31f3a5d89f8534 verde
- Decisão A (pedido v048, linha 97): `autor-ate-o-merge.md:7` traz os 15 min, o `gh pr checks` com o laço da `esperar-estado`, a leitura do motivo e a devolução ao mesmo autor sem esperar relato nem dono; `jarvis.md:31` aponta para lá. Cumpre.
- Decisão B (linha 98): "Você não implementa código." (`jarvis.md:8`), triagem "Faço eu" com descrição de PR e renovação de rótulo (`:23`), detalhe em `conferencia-da-entrega.md:14-17` (modelo do PR, `gh pr edit --body-file`, abrir e mesclar com o `tech-lead`, FILA-22; o rótulo `afrouxa-regra` nas condições do R-CONTRIB, igual a `docs/regras/R-LIMITES.md:54`). O destaque `[afrouxa-regra: ...]` está no título do PR, como a decisão pede. O `.github/pull_request_template.md` existe no Forge e no modelo de projeto (R-NEUTRO). Cumpre.
- Diretriz 25: a frase tirada de `jarvis.md:15` (tabela pedido × entregue; a pessoa valida e faz o merge na `main`) está literal em `skills/fluxo-do-pedido/SKILL.md:12`, citada por `jarvis.md:13` com "leia antes de responder" e coberta pelo invariante `**pedido × entregue**` da skill; o merge na `main` segue no R-MAIN. Nenhuma regra saiu sem ficar na skill citada.
- Orçamento: `jarvis.md` 7866 → 7885 caracteres; `test_jarvis_nucleo`, `test_orcamento_instrucao` e `test_invariante_gatilho` locais: 54 testes OK; `test_forge.RegrasInviolaveis` (trechos, regra e porque dos invariantes novos): 3 OK.
- Hook: `gh pr edit` está em `GH_FORA_DAS_TRAVAS` (`hooks/conformidade.py:520`) e o `afrouxa-regra` passa pela conferência da conta (`aplica_afrouxa_regra`); o texto não manda o Jarvis a um caminho barrado.
- Commits: três, Conventional Commits em português, um por decisão mais o fragmento do changelog.
