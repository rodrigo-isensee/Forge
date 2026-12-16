---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: 1f6fae5402704d213f962518cdb7ec1978ccd037
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2505, SIMPLIFICA-BRIEFS lote 1, PR 1559)

Escopo: o diff de `327441778` a `1f6fae54` (3 arquivos, 4 linhas a mais e 1 a menos, só texto de skill e o fragmento do changelog). A pergunta da etapa: a prova trocada nos 4 casos afrouxa regra? Resposta: **sim**, e o corte (`docs/kanban/simplifica-briefs-lote1.md`, seção 4) manda parar e levar a pergunta ao dono nesse caso.

## Achados
- A1 (bloqueante) skills/checagem-do-brief/por-tema.md:9 · Afrouxa: forge-check docs só confere a forma; o pr --previo confere também autoria, commit no HEAD, desatualizado, blob e parecer divergente (bin/forge-check:2339). O texto tira "autoria e validade cobradas antes do QA" e as joga para o fechamento. Sem decisão do dono (R-DECISAO).
- A2 (bloqueante) skills/checagem-do-brief/por-tema.md:9 · O caso "CI do commit: pendente" vale para qualquer veredito; com aprovado, a prova vira docs mais ci: "lida na hora", que abre aprovar sem CI verde no Revisar-sha, contra o PARECER-LE-O-CI do R-REVIEW. Limitar o caso ao CI do commit do parecer.
- A3 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:17 · Proposta em patch sem PR não tem CI: "mais a linha ci: lida na hora" não se cumpre nesse caso. Dizer o que vale ali (sem linha ci:, ou a prova do autor).
- A4 (recomendado) skills/checagem-do-brief/por-tema.md:9 · A troca que não afrouxa: manter o pr --previo nos 4 casos e mudar só o esperado, "rc!=0 e a única violação é a linha do caso" (parecer: reprovado, blob diferente, ci: ausente); autoria e commit seguem provados antes do QA.

## Sondas

## Parecer
Reprovado. A mudança é pequena e bem escrita, o teto e o escopo (só texto de skill, nada em `bin/` nem em `tests/catraca.py`) estão cumpridos, o fragmento do changelog existe e os trechos protegidos de `tests/config.json` e de `tests/test_modelos_projeto.py:140` continuam no texto. O problema é o julgamento "Afrouxa regra: não" do PR.

O argumento do PR ("nos 4 casos o PQ antigo não pode passar, então não pegava defeito ali") confunde o `rc` com a saída: com veredito `reprovado`, o `forge-check pr --previo` sai com `rc=1`, mas lista junto as violações de autoria (parecer gravado sem a ferramenta Write), de parecer ausente do HEAD, de `commit:` desatualizado e de parecer forjado (`cmd_pr`, docstring em `bin/forge-check:2339`: "desatualizado, reprovado, autoria, aceite, forma e blob seguem violação"). Essas linhas pegam defeito real antes do QA, que é o que o item Parecer antigo dizia ("a autoria e a validade do parecer são cobradas antes do QA, não só no merge"). O `forge-check docs` não confere nenhuma delas. O próprio critério de reversão do PR admite o risco (defeito de autoria ou blob chegando ao fechamento).

Pelo corte, seção 4, a etapa para aqui e a pergunta vai ao dono pelo Jarvis, uma só: "posso trocar o PQ do parecer reprovado e do parecer sem PR pelo `forge-check docs`?". O caminho que dispensa a pergunta é o A4: o mesmo `forge-check pr --previo`, com o esperado escrito por caso, o que resolve o "não cumprido" falso sem tirar controle. Se o dono disser sim à troca, A1 cai, e o título do PR leva o destaque de afrouxamento; A2 segue valendo em qualquer caso.

Regras de leitura alcançadas pelo diff: R-REVIEW (PARECER-LE-O-CI), R-DECISAO (afrouxamento com destaque), R-PROVA. Ferramentas: o CI do head está verde (abaixo), com a mutação das specs do diff e a catraca verdes; o diff não tem guarda de código, então nenhum mutante a declarar.

- ci: 1f6fae5402704d213f962518cdb7ec1978ccd037 verde
