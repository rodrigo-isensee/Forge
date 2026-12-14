---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: dab9469d7cfba6fbf954acfa42b2451dcbb74ca1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (uso da cota de CPU do cgroup, PR 1436)

Etapa E1.1928, brief v049-tech-lead-1029, head dab9469d, base 7720723. Revalidação só no delta 23684984..dab9469d; a rodada E1.1880 (head 23684984) aprovou o código.

- ci: dab9469d7cfba6fbf954acfa42b2451dcbb74ca1 verde
- delta lido: `forge-check parecer delta docs/reviews/v049-mutante-uso-da-cota.md` (revalida: não, o domínio não mudou)
- antes de começar: `gh pr view 1436 --json headRefOid` deu dab9469d, sem commit depois

Contagem por severidade: 0 bloqueantes, 0 recomendados nesta rodada.

## Parecer
Aprovado. O delta é só a integração da base e pareceres, sem código novo da branch.

- **Merges da develop:** ded5f0ca (8d4d6399 + a38a4377) e 0f137cd5 (ded5f0ca + 77207233). Nos dois, `git merge-tree --write-tree` dá a mesma árvore do commit (3e1e0cd4 e 8e1571d8) e `git show --remerge-diff` sai vazio: nenhuma resolução à mão.
- **Código do delta igual ao da develop:** fora `docs/reviews`, `docs/qa`, `docs/security` e `.forge`, `git diff 23684984 dab9469d` é igual, linha a linha fora o `index`, a `git diff e71f1022 7720723` (14 arquivos, entre eles `hooks/conformidade.py` e `tests/`). Os pareceres de outras branches também batem com os da develop.
- **`bin/forge-testes`:** recebe só o que a develop mudou em e71f1022..7720723 (o `test_pq_sem_variavel_skills` no conjunto e no mapa da `esperar-estado`); diff idêntico fora a linha `index`.
- **Patch da branch preservado:** `git diff e71f1022 23684984` e `git diff 7720723 dab9469d`, sem os pareceres, são iguais fora as linhas `index` e `@@` (posição).
- **Commits próprios no delta:** 1968a726, 72e3a81c e 8d4d6399 só tocam os pareceres de segurança, review e QA; o 8d4d6399 versionou por engano `.forge/pareceres/v049/qa-engineer-1881.md`, e o dab9469d o tira (só esse arquivo, −23). Em dab9469d não há nada em `.forge/`.
- **A1 da rodada E1.1880** (recomendado, `inf` com razão subnormal) segue como cartão depois do merge, sem mudança no delta.
