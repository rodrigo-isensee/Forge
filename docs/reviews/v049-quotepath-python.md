---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-python
commit: 4383d34aef99d11b9cf4b213e877281d8457c085
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.154, PR 1174, stack python, entrega E1.146)

Instância diferente do autor; cópia própria `/root/.forge-contrib/wt/v049-quotepath-python-tech-lead-2` no head 4383d34a, contra a base e89da3bc.

## O que foi conferido
- **13 chamadas:** a linha do Pronto rápido em `stacks/python/pronto.md:7` tem 13 `git -c core.quotePath=false diff` e nenhum `git diff` sem o `-c`; o `git merge-base` e o `git hash-object` ficam como estavam (não listam nome de arquivo).
- **Falha fechada mantida:** o `set -e` e o primeiro `git diff ... >/dev/null` seguem no início; o `--line-prefix=./` segue nas três listas dadas à ferramenta. O falso de `git` do `diff_falha` (`tests/test_prepush_k152.py:97`) passa a achar o `diff` em qualquer posição dos argumentos, então segue barrando com o `-c` antes do subcomando; o mutante M1 de `tests/mutantes/v048-pronto-falha-fechado.json` morre no head.
- **Specs antigas realinhadas:** M1 e M2 de `v048-prepush-local-so-o-que-mudou.json` e M1 de `v048-pronto-falha-fechado.json` apontam para o texto novo; `forge-mutante --conferir --base e89da3bc` diz que o trecho de cada spec do diff está no lugar; `--cobertura` rc=0 (só "spec editada", informativo).
- **Mutantes do item:** `tests/mutantes/v049-quotepath-python.json`, M1 (ruff check), M2 (ruff format) e M3 (mypy) morrem todos pelo `tests/test_python_quotepath.py`, que liga `core.quotePath` na config do projeto do teste para o `-c` do comando ser o que decide, e confere as três chamadas com `./src/ação.py` literal. Teste de comportamento, não leitura da fonte.
- **Junção com o PR 1172 (já na develop, a9fa23d7):** `git merge-tree --write-tree origin/develop 4383d34a` sai limpo (árvore a55261c4). A mudança em `tests/test_prepush_k152.py` é idêntica nos dois lados (a árvore juntada não difere da develop nesse arquivo); `v048-pronto-falha-fechado.json` muda em entradas distintas (M1 python aqui, M3/M7/M8 node-react lá). Na árvore juntada, as 20 specs que apontam para `stacks/python/pronto.md` ou `stacks/node-react/pronto.md` acham o seu trecho; `git diff` sem o `-c` sobra só na prosa das linhas 9 e no Stryker da node-react (fora do escopo).
- **Tamanho (H1):** 2 linhas de código (`pronto.md`), um comportamento; changelog em `changelog.d/v049-quotepath-python.md`.
- **Commit:** um só, Conventional Commits em português, mensagem clara.
- ci: 4383d34aef99d11b9cf4b213e877281d8457c085 verde

## Achados
- A1 (recomendado) stacks/python/pronto.md:9 · a prosa afirma que nome com aspa, barra invertida, tabulação ou quebra de linha segue entre aspas e a ferramenta barra; nenhum teste prova esse ramo (falha fechada para nome que o git ainda cita). Cartão: caso de teste com nome com aspa esperando rc!=0.

## Parecer
Aprovado. A troca faz o que o E1.146 pede, nas 13 chamadas, sem afrouxar a falha fechada (`set -e`, `./`), com mutantes do item mortos, specs antigas no lugar e junção limpa com o PR 1172. A1 é recomendação e vira cartão depois do merge (`R-REVIEW`).
