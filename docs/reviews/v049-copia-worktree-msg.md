---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-worktree-msg
commit: 42f26450ef8962baeec1edc1e8daf8fa0542cb52
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049-copia-worktree-msg (PR 1327, E1.1003)

## Escopo lido
- Diff `cb5bf17b..42f26450`: `bin/forge-copia` (7 linhas de código, um comportamento: H1 dentro do teto), `bin/forge-testes` (uma linha no MAPA), `changelog.d/v049-copia-worktree-msg.md`, `tests/test_forge_copia_worktree_msg.py`, `tests/mutantes/v049-copia-worktree-msg.json`.
- Commits: `5745e153` fix(copia) e `42f26450` test(testes), Conventional Commits em português, um por mudança coerente.

## Verificação
- Cartão (I-247): na falha do `update-ref` de criação, `existe(".", ref)` separa os dois casos; com a branch, a mensagem de hoje; sem ela, "o git recusou criar a branch ... use forge-copia clone". rc 1 nos dois ramos, sem `worktree add` nem `update-ref -d`: nada criado nem apagado. Faz o que o cartão pede, nem mais.
- Teste novo: o ramo de falha roda o script real (subprocesso com `python3 -I`, HOME e config do git isolados) com um shim de `git` que recusa só o `update-ref -m`; compara o retrato de refs, status e worktrees antes e depois. O outro ramo cria a branch de fato. Teste de comportamento, não de texto da fonte.
- Rodado aqui: `python3 -m unittest tests.test_forge_copia_worktree_msg` (FORGE_SUITE_PROCS=1): 2 testes, OK.
- Mutantes de `tests/mutantes/v049-copia-worktree-msg.json` (a guarda `bin/forge-copia:249`, trocada por verdadeiro e por falso): `bin/forge-mutante` no rev 42f26450ef89, os dois morreram. Uma guarda mudada, um mutante por sentido.
- Conflito com o PR 1325 (`melhoria/v049-testes-corte-barato`): o diff dele em `bin/forge-testes` não toca a linha `bin/forge-copia` do MAPA; `git merge-tree` dos dois heads sai sem conflito.
- Integração: o PR só entra depois da 0.49.3 na main (ordem do brief); o PR está em rascunho.
- ci: 42f26450ef8962baeec1edc1e8daf8fa0542cb52 verde
- CI do head (`gh pr checks 1327`): suíte 1/10 a 10/10, instalação, verificações longas, passos, python 3.14, teto de pulados, árvore já provada e catraca (conferência) verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.

## Parecer
Aprovado no head 42f26450. Correção mínima e correta da mensagem enganosa, com o ramo de falha provado por teste de comportamento e a guarda coberta por mutante morto nos dois sentidos.
