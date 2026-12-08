---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: be70fd31399f8c81fe93644863b166168a48ce05
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1017, PR 1329, cartão LIMPEZA-CLONES-VELHOS, PR-9), volta 2

Revalidação (H3, R-REVIEW) do parecer aprovado no head ecd32548. Li só o delta ecd32548..be70fd31 que `forge-check parecer delta` aponta no domínio (sem o que veio da develop): `bin/forge-testes`.

- delta lido: o merge be70fd31 (pais ed45164c e 545340c1, a develop no Base-sha) difere da develop só em `bin/forge-testes`, e o PR não muda mais nada fora dos seus arquivos. O `scripts/jarvis-forge`, o `tests/test_jarvis_forge_limpeza.py`, as duas specs de mutante e o fragmento do changelog estão iguais aos do head aprovado.
- conflito do MAPA: a entrada `bin/forge-copia` ficou com a união. Tem o `test_forge_copia_worktree_msg`, que veio da develop, e o `test_jarvis_forge_limpeza`, do PR, e mantém o comentário das duas origens. A entrada `scripts/(jarvis|jarvis-forge|...)` segue igual à do head aprovado. `git diff --check` está limpo.
- ci: be70fd31399f8c81fe93644863b166168a48ce05 verde
- checks do sha revisado: todos concluídos e verdes, `instalação (python 3.14)` incluso, fora `bateria (espera parecer)`, que espera o parecer.
- testes afetados (FORGE_SUITE_PROCS=1): `tests.test_testes_tocados` passou com 219 OK (1 pulado) e `tests.test_jarvis_forge_limpeza`, com 13 OK.
- mutantes: o delta não muda nenhuma linha de guarda, só uma tupla do MAPA. Não precisa de mutante novo, e as specs do PR não mudaram.

## Parecer
Aprovado no head be70fd31. A ordem do merge continua a mesma: o PR fica em rascunho até a PR-5 e a 0.49.3 estarem na main (E1.1002).
