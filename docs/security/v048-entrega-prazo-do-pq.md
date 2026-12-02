---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prazo-do-pq
commit: 453b5174c6a7c8c6222b06b5f334a957230f6fe9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1299, PR 1130, prazo do PQ com CI verde)

- ci: 453b5174c6a7c8c6222b06b5f334a957230f6fe9 verde

Lido: o diff contra a develop (Base-sha 6cefa9bd) em `bin/forge-check` (`rodar_prova`, `conferir_provas`), `tests/test_forge_run.py`, `tests/mutantes/v048-entrega-prazo-do-pq.json` e o fragmento de changelog. CI: os check-runs do próprio 453b5174 estão todos concluídos em sucesso ou pulados (as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `teto de pulados (python 3.12)`, `catraca`, `espera`); o head do PR já está em 18da5397, descendente só com `docs/qa/` (parecer de QA).

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência da entrega, R-PROVA).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

1. **Forjar o "CI verde" (outro head, outra branch, cache).** O pendente só sai quando `prova_do_ci` (inalterada, `bin/forge-check:11452`) devolve linhas sem reprovação (`bin/forge-check:11399`). Ela lê o PR da branch pelo `gh` sem cache, exige `headRefOid` igual ao head entregue antes e depois do `gh pr checks`, recusa nenhum check e exige presentes e em `pass` os checks protegidos e os 13 `JOBS_DO_AGREGADOR` (as 10 partes da suíte, que cobrem o discover inteiro de `tests/`, as duas baterias e o teto de pulados). PR de outra branch ou de fork com o mesmo nome só passa se estiver no mesmo commit, e aí o CI rodou o mesmo código. O head é o da branch (`sha_do_commit`) e a worktree que roda o PQ precisa estar nele e limpa (`estado_da_worktree`, `bin/forge-check:11536`), então o PQ que estourou e o CI lido são do mesmo commit. Um `gh` falso no PATH de quem confere forja a leitura, mas é a mesma confiança que a entrega do Forge já dá ao `prova_do_ci` (`bin/forge-check:11643`); nada novo.
2. **Falha fechada.** Sondas com a `prova_do_ci` real e um `gh` falso no PATH (prazo em 1 s, PQ que dorme 30 s): outro head, nenhum check, só 1 job verde, uma parte da suíte em `skipping`, uma em `pending` e saída do `gh` ilegível dão `passou de 1 s` com reprovação; só com os 13 jobs em `pass` no head certo sai o pendente sem reprovação. O `OSError` e a prova que roda e diverge seguem reprovando; a chamada ao CI só acontece no estouro do prazo (`lambda` em `bin/forge-check:11517`). Fora do Forge, os `JOBS_DO_AGREGADOR` não existem e o caminho fica inerte (segue reprovando): fechado, não é segurança (o review pode querer anotar).
3. **R-PROVA além da DECISÃO DO DONO 29/11 21:29.** A decisão aceita o estouro do teste local "com o mesmo teste verde no GitHub, no mesmo head". O PQ `cmd` reexecutado só pode ser `python3 -m unittest <módulo>` ou git de leitura (`scripts/reexecutar-provas.py:45`); não há módulo de teste fora de `tests/` no Forge, e a suíte do CI cobre o discover de `tests/` com a guarda de completude, então o teste do PQ está dentro do CI verde exigido. Alvo inexistente falha rápido no carregamento do unittest (não chega ao estouro). Resíduo dentro da decisão: os termos `contém`/`igual` da espera do PQ não são provados pelo CI (só o verde do teste). O caso continua visível: a linha diz `pendente` com aviso e o motivo, não `ok`.

Teste novo de abuso rodado aqui: `python3 -m unittest tests.test_forge_run.PrazoDoPqComCi -v`, 4 testes, OK (eles trocam a `prova_do_ci` por uma falsa; a falha fechada da real ficou provada pelas sondas acima).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a suíte nova e sondas locais com `gh` falso em pasta temporária; `gh api` só de leitura para os check-runs do sha revisado.
