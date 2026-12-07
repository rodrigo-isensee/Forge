### Corrigido
- forge-abrir-pr recusa abrir o PR da branch que conflita com a base (git merge-tree --write-tree), com até 5 arquivos na falta; o merge-tree que falha também recusa, sem afirmar conflito (v049 E1.846, metade do ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI)
