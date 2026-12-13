---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-todo-modulo-prazo
commit: 40f42137378a9eab082ab3575849f84f5de0c8da
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1803, PR 1438, cartão TIMEOUT-FIXO-TODO-MODULO-CARREGA)

- ci: 40f42137378a9eab082ab3575849f84f5de0c8da verde
- suíte: 40f42137378a9eab082ab3575849f84f5de0c8da rc=0 módulos=test_ambiente_git

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:20 · `da_biblioteca` chama de biblioteca padrão tudo sob sysconfig stdlib, e /usr/lib/python3.14/dist-packages (e o site-packages de um CPython sem venv) fica sob ela: terceiros também ficam carregados. Sem efeito hoje (tests/ só usa a padrão); ajuste o comentário ou exclua site.getsitepackages().

## Parecer
Aprovado. O diff (head 40f42137, um commit só, sem commit posterior de código: `gh pr view 1438 --json headRefOid` = 40f42137) troca o código embutido no teste por `tests/apoio_carga_dirigida.py`, que mantém carregados os módulos de origem embutida, congelada ou na pasta da biblioteca padrão e segue descartando os demais e restaurando o `sys.path` a cada módulo.

Confere o mesmo (pedido do brief): a biblioteca padrão está sempre no caminho, então mantê-la carregada não faz um módulo de tests/ carregar só pelo anterior; o que o anterior traz por caminho próprio (inclusive com nome de módulo da padrão, o caso `this`) tem origem fora dela e é descartado. Os dois testes novos provam os ramos de falha por comportamento, em pacote temporário: módulo que não carrega reprova (`quebrado` no stderr) e módulo que só carrega pelo anterior reprova (por caminho e por nome sombreado). O `assert` de caminho só mudou de arquivo (texto igual).

- Mutação (Controlador, fora do sandbox, /tmp/claude-0/forge-mutantes-v049-melhoria-v049-teste-todo-modulo-prazo-tech-lead.log): TM1 a TM5 morreram, rc=0; um mutante por guarda mudada (import, `if not da_biblioteca`, `return` da origem com dois mutantes, restauração do caminho).
- Pronto (Controlador, 3.14): 1450 testes afetados, OK (skipped=3), rc=0.
- Rodado aqui: `python3 -m unittest tests.test_ambiente_git.ModoDirigido` · Ran 3 tests in 12.932s · OK.
- Tamanho (H1): 32 linhas em tests/apoio_carga_dirigida.py mais o ajuste do teste, dentro do teto; um comportamento.
- `docs/engineering/praticas.md` não tem regra "decidida por: leitura"; nada a ler à mão além do checklist.
- Entregar contra os commits: código, testes, mutantes declarados e fragmento do changelog no commit 40f42137; nenhum item pendente.
