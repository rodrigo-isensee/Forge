---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-modelo-qa
commit: dff470f9f977d248858acd81d6e56e0647d72091
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

E1.2093, review do PR 1472 no head dff470f9 (1.ª rodada, tudo listado). Diff desde a base ae04ec12: a spec `tests/mutantes/v049-modelo-parecer-linha-ci.json` ganha o mutante LC2 e o fragmento `changelog.d/v049-mutante-modelo-qa.md`.

## Sondas

## Parecer
Aprovado. O item faz o que o cartão H2 da triagem E1.2082 pede, sem excesso: declara o LC2, que apaga a linha `- ci: <sha40> verde` do modelo de QA, ao lado do LC1 do modelo de review, com o mesmo teste declarado.

- Spec: o `de` do LC2 aparece exatamente uma vez em `templates/projeto/docs/qa/_modelo.md` (linha 29); `bin/forge-mutante --conferir --base ae04ec12 --rev HEAD` rc 0, "conferidas: o trecho de cada spec do diff está no lugar". O id LC2 não repete o LC1 no arquivo.
- Mutante LC2: o `bin/forge-mutante --ids LC2` recusou pela carga (R-TETO, load1/nproc 1.00 no teto 0.75, nada executado). Apliquei à mão, num script Python com `PYTHONDONTWRITEBYTECODE=1` que troca o trecho uma vez, roda o teste declarado em ambiente limpo e restaura o texto: com o mutante, `FAILED (failures=1)` (morto); restaurado, rc 0; `git status` limpo depois.
- Teste: `ModelosLinhaDoCI` já lê os dois modelos, afirma o mínimo de 2 (item 11 do checklist) e conta exatamente 1 linha por modelo; não falta teste novo, e o PR diz por quê.
- Tamanho (H1): 10 linhas de spec de teste e 2 de fragmento, nenhuma de código. Commit único, Conventional Commits em português, fragmento em `changelog.d/` sem tocar o `CHANGELOG.md` nem a versão. Nada afrouxa regra; R-NEUTRO sem termo de projeto.
- CI: `gh pr checks 1472` no dff470f9 (run 49240636495, headSha conferido), todos concluídos e verdes; só `bateria (espera parecer)` pendente, fora da linha.

- ci: dff470f9f977d248858acd81d6e56e0647d72091 verde
