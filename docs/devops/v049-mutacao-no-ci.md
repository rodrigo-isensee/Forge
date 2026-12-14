---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 26ca0adba3a7a407d1e66a36b112f802e1ad1650
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049-mutacao-no-ci (PR 1447, E1.2158), revalidação da volta 2

Revalidação só do delta `a8be3edf..26ca0adb` no domínio de devops (`.github/workflows/ci.yml`); o parecer anterior (aprovado sobre a8be3edf) segue valendo no resto. O head do PR é 067c79c4, que só soma o parecer de review sobre 26ca0adb (diff só em `docs/reviews/`). O autor do código também é devops-engineer; este parecer é o portão independente.

- ci: 26ca0adba3a7a407d1e66a36b112f802e1ad1650 verde via 067c79c46b7ff70c0e1a171c8f4d71c845e16cef (run 49349106605: suíte 10/10, `mutação (lista das specs)`, `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)`, instalação, teto de pulados e `árvore já provada` em pass; `bateria (pareceres)`, `bateria` e `catraca` esperam o parecer ou o rótulo)
- contagem: 0 bloqueante, 1 recomendado

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes nesta estação, então o workflow não foi lintado localmente; o CI verde e a leitura do diff cobrem o delta. Instalar por `scripts/preparar-estacao.sh`.

## Delta
- `if:` do job `mutacao-lista`: operandos invertidos (`github.ref != develop || event_name != push`), equivalente lógico ao anterior (só não roda no push da develop); o job `mutacao` mantém a forma original e o teste fixa as duas. Sem `skipped` em PR: o agregador continua exigindo `success`.
- Passo da lista: `git diff` com `:(glob)tests/mutantes/**/*.json` passa a ver subpastas; nome fora de `[A-Za-z0-9._-]` ou em subpasta reprova com `exit 1` em vez de sumir da matriz (A3 da segurança). Não afrouxa: a perna vazia só vale com diff sem spec. Nomes só são impressos via `echo "$descartadas"` (variável, não interpolação de `${{ }}` em `run:`), e `git diff --name-only` escapa quebra de linha, então não abre comando de workflow.
- Sem mudança em `permissions:`, `uses:`, `needs:`, `timeout-minutes` nem segredos; sem `continue-on-error` nem `[skip ci]` (R-VERIFY; o `|| true` do `grep` só tolera lista vazia, a falha de nome inválido vem do `exit 1`); sem custo novo (R-CUSTO); nada escreve na `main` (R-MAIN).
- Testes (`tests/test_ci_mutacao_job.py`, `tests/test_suite_partes.py`) e a spec v046: fora do domínio, lidos só pelo vínculo com o workflow; o CI deles está verde.

## Parecer
Aprovado. Mudança de `.github/`: o push de workflow, se a catraca pedir, é do dono; avisar o `tech-lead`.
