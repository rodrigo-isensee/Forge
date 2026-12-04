---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-python
commit: 4383d34aef99d11b9cf4b213e877281d8457c085
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.156 (PR 1174, Pronto rápido da stack, pre-push)

Escopo: diff `origin/develop...4383d34a` (7 arquivos): `stacks/python/pronto.md:7` passa a ler cada lista com `git -c core.quotePath=false diff`, o texto da linha 9, as specs de mutante v048 ajustadas, a spec nova `tests/mutantes/v049-quotepath-python.json`, o git falso de `tests/test_prepush_k152.py:97` e o teste novo `tests/test_python_quotepath.py`.

## Gatilhos
Gatilhos: hook de envio (pre-push.local gerado pelo forge-init), controle que analisa entrada (lista de nomes de arquivo do diff).

## Achados
- A1 (recomendado) stacks/python/pronto.md:7 · a lista de nomes sai sem aspas para a linha de comando e passa por expansão de glob: arquivo chamado `src/[é]*.py` some e outro é conferido duas vezes. Já valia para nome ASCII; o quotePath=false estende ao acentuado. Correção: `set -ef` no início.

## Sondas

## Detalhe dos achados
**O que o brief pediu.** (1) Nome de arquivo não vira opção: segue o `--line-prefix=./` em todas as listas; sonda com `src/-ção.py` gerou `./src/-ção.py` nas três chamadas. Nome com NBSP e `--fix` no meio (`src/a --fix.py`) chegou como uma palavra só (o IFS padrão não separa no byte não ASCII). (2) Falha fechada do primeiro diff: segue em `stacks/python/pronto.md:7` (`set -e; git -c core.quotePath=false diff ... >/dev/null`); o git falso de `tests/test_prepush_k152.py:97` agora casa `diff` em qualquer posição, então o teste `ProntoFalhaFechado` continua exercitando a forma com `-c`; rodei o teste (OK) e uma sonda com o diff falhando (rc=1, nenhuma ferramenta chamada). O `-c` na linha de comando tem precedência sobre a config do repositório, e o teste novo liga `core.quotePath=true` no projeto para provar isso. (3) Nome com aspa ou barra invertida segue entre aspas e vira caminho inexistente: sonda com `src/a"b.py` mostrou `./"src/a\"b.py"` dado à ferramenta, que barra com a ferramenta real (falha fechada, como a linha 9 diz).

**A1, expansão de glob na lista.** Evidência: `stacks/python/pronto.md:7`, cada `$(git -c core.quotePath=false diff --name-only ...)` sem aspas é expandido pelo shell. Sonda (com `core.quotePath=true` no projeto e ferramentas falsas): arquivos `src/[é]*.py` e `src/é1.py` commitados geraram `check ./src/é1.py ./src/é1.py` nas três chamadas; `src/[é]*.py` não foi conferido. Com nomes ASCII (`src/[e]*.py` e `src/e1.py`) o resultado é o mesmo, então a falha é anterior a este PR; o PR só tira o acentuado da falha fechada acidental (antes saía entre aspas e octal, inexistente, e barrava). Caminho de ataque: quem envia (pessoa ou agente) commita um arquivo com nome de glob que casa outro arquivo e não a si mesmo e escapa do Pronto rápido local naquele arquivo. Ganho limitado: o CI roda o Pronto completo na pasta inteira e pega o arquivo; o pre-push é portão de conveniência. Severidade: baixa. Correção mínima: trocar `set -e;` por `set -ef;` no início do comando (desliga a expansão de glob; os pathspecs `"*.py"` e `"src/*.py"` estão entre aspas e vão ao git, sem efeito), ajustar o `de` das specs `tests/mutantes/v048-pronto-falha-fechado.json` (M1) e um teste que commite `src/[x]*.py` e `src/x1.py` e espere os dois nomes na chamada. Esforço: P. Dono: o autor do item (dono da stack). Também vale para `stacks/node-react/pronto.md:7`, que tem a mesma forma (fora do escopo: cartão).

Testes rodados (no head, máquina com carga baixa): `python3 -m unittest tests.test_python_quotepath tests.test_prepush_k152.ProntoFalhaFechado` (3 testes, OK) e as sondas S acima num arquivo de teste fora da árvore. A suíte inteira vale pelo CI do head: `gh pr checks 1174` rc=0, todos os checks do PR em pass (suíte 10/10, instalação, bateria, catraca). O mutante não rodei: a spec nova cobre a troca da lista e não é a guarda de segurança; a falha fechada tem a spec v048 ajustada, verde no CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, git e unittest locais; o linter de segurança da stack e o gitleaks não se aplicam ao diff (texto de comando e testes, sem segredo).
