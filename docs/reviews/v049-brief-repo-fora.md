---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: d7e81eeb61e35dc5833e53267ae06c4c30f9981c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1734, PR 1427, revalidação da volta 1)

Etapa E1.1734: revalidação do review E1.1731 (reprovado em a010f9b0) no head d7e81eeb. Por `gh pr view 1427 --json headRefOid`, o head é d7e81eeb61e35dc5833e53267ae06c4c30f9981c, o commit de correção da volta 1, sem commit depois dele.

## Delta lido
- `forge-check parecer delta docs/reviews/v049-brief-repo-fora.md`: intervalo a010f9b0a66081f246bb78d19180d302188cf7a3..d7e81eeb61e35dc5833e53267ae06c4c30f9981c; no domínio: changelog.d/v049-brief-repo-fora.md, skills/checagem-do-brief/por-tema.md, tests/test_brief_repo_fora.py. Nada fora dele foi relido.

## Verificações
- ci: d7e81eeb61e35dc5833e53267ae06c4c30f9981c verde
- Origem da linha acima: `gh pr checks 1427`, run 49065720041 com headSha d7e81eeb: suíte 1/10 a 10/10, instalação, verificações longas, passos, python 3.14, teto de pulados, catraca (conferência) e árvore provada em pass; só `bateria (espera parecer)` pendente, que espera o parecer.
- A1 resolvido: skills/checagem-do-brief/por-tema.md:6 troca "outro repositório que não o Forge" por "repositório diferente do que guarda o pedido e os briefs (fora do repositório de controle do pedido)"; a linha 5 (`forge-copia clone` num projeto, clone de revisão) deixa de ser contradita, porque o projeto que guarda pedido e código no mesmo repositório não cai no gatilho.
- A2 resolvido: a forma local passa a `git worktree add --no-track -b <b> <destino> <base>`.
- Teste novo cobre as duas correções: `python3 -I tests/test_brief_repo_fora.py` no head → `Ran 5 tests ... OK`. Mutantes à mão (arquivo restaurado depois de cada um, `git status` limpo): linha removida → `FAILED (failures=4, errors=1)`; gatilho de volta a "em outro repositório que não o Forge" → `FAILED (failures=1)`; `<base>` removido → `FAILED (failures=1)`.
- R-NEUTRO: a linha e o fragmento do changelog não citam projeto, nome nem stack (lidos; o único nome é a ferramenta `forge-copia`, da fábrica); a Neutralidade roda na suíte do CI, verde.
- Diff segue em 3 arquivos, regra de 1 linha, abaixo do teto H1; sem guarda de código, sem mutante a declarar.

## Parecer
Aprovado. O delta da volta 1 corrige A1 (gatilho restrito ao repositório diferente do de controle, como na ordem do dono) e A2 (base explícita no worktree), com teste que falha sem cada correção, e o CI do head está verde.
