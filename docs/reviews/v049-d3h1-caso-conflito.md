---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-d3h1-caso-conflito
commit: 6636cf5be3e2d6a0708a1dbcf3af04995a43e334
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (E1.2476, PR 1555)

Escopo: o caso novo de conflito no `merge-tree` resolvido com o valor da base (E1.2469), no head `6636cf5be3e2d6a0708a1dbcf3af04995a43e334`. Diff: `tests/test_catraca.py` (+6), `tests/mutantes/v0480-d3-teste-enfraquecido-8.json` (+1 teste declarado), `changelog.d/v049-d3h1-caso-conflito.md`. Não toca `tests/catraca.py` nem `bin/`.

## Parecer
Aprovado.

- Faz o que o pedido pede, nem mais nem menos: `tests/test_catraca.py:716` monta a branch aprovada com `), 4,`, a develop com `), 5,`, o conflito resolvido com o texto da develop, e afirma `achadas == []`. Contra a base não há valor trocado (o conjunto `da_branch` fica vazio); contra a aprovada crua (o recuo do `aprovado_com_a_base` no conflito) há. Só a guarda de `tests/catraca.py:866` separa os dois, que é o que o caso precisa exercitar.
- Sem afrouxar asserção: o teste antigo segue declarado na spec, `de` e `para` iguais; a asserção nova é igualdade estrita com a lista vazia, e o helper `volta_com_a_base` ainda afirma o `commit_aprovado` antes de medir.
- Mutante da guarda de `tests/catraca.py:866` reproduzido à mão numa cópia (`git archive` do head, troca `and (arq, nome) in da_branch]` por `]`): o teste novo falha, o teste antigo declarado passa. Confirma o diagnóstico do PR (o caso antigo já é absorvido pelo merge limpo). O `forge-mutante` local recusou pela carga da máquina (load1/nproc acima do teto); vale o job do CI, que registra as duas guardas da spec como mortas.
- Afetados locais: `python3 -m unittest tests.test_catraca.TestesAfrouxados`: 28 testes, OK.
- Critério de reversão presente no PR; fragmento de changelog no formato; commits em Conventional Commits, um por mudança.

- ci: 6636cf5be3e2d6a0708a1dbcf3af04995a43e334 verde
Run 49717790590 no head: suíte 10/10, instalação, catraca (conferência), mutação das specs do diff, verificações longas, todos `pass`; pendente só o que espera o parecer.
