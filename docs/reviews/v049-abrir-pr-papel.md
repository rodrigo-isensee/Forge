---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-papel
commit: cd829776e39f47be4c862a6e9cfdbbe69fd6e823
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4257), PR 1898, a chamada do forge-abrir-pr segue o papel do gh pr create

## Rodada 1 (E1.4257, head cd829776)
Escopo: diff `28756934..cd829776`, 4 commits, 7 arquivos: `hooks/conformidade.py` (+53/-0), o teste novo, 4 specs de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: cd829776e39f47be4c862a6e9cfdbbe69fd6e823 verde
  - Run 52334182459, rodada 1, `success`: suíte 1 a 10 no 3.12, mutação das 4 specs, verificações longas, instalação, passos e teto de pulados. Catraca: run 52337542300, `success`.
- Teste do diff: `python3 -m unittest tests.test_conformidade_abrir_pr_papel` dá `Ran 6 tests`, `OK`.
- Sondas diferenciais: 17 linhas, em 2 modos (projeto e sessão do Forge) e 2 papéis, no hook da base e no do head. O hook só lê a linha; nada foi executado. Mudaram só 4 linhas por modo, todas da sessão principal e todas de livre para recusada. Nenhuma foi de recusada para livre.

### O que o brief pediu
- **Mesmo papel do `gh pr create`:** sim. As duas travas leem `pode("pr_criar")`, que em `hooks/conformidade.json` é só o `tech-lead`, e dão a mesma forma de recusa. Vale no projeto e na sessão do Forge. O pedido de ajuda (`--help`) é recusado nas duas.
- **O tech-lead continua abrindo:** sim. As 39 grafias do teste passam para ele nos dois modos, e nas sondas nenhuma linha dele mudou.
- **Ler ou citar continua livre:** sim nas formas comuns (`cat`, `sed`, `grep`, `git diff`, mensagem de commit, laço de leitura, `py_compile`, `unittest`). A exceção, declarada no PR, está no A1.
- **Custo do hook:** o PR declara 7094725 passos e 6816 subprocessos na base e no head. Não refiz a medida. A leitura a sustenta: o contador (`tests/apoio_volta_unica.py`) soma chamadas, inícios de função e voltas de laço, e o diff só acrescenta fora das guardas comparações com `in`, que não contam. O teto não mudou, e o CI no 3.12, com ruído zero, passou.
- **Tamanho:** 53 linhas de código, abaixo do teto de `R-REVIEW` (H1), e um comportamento: a chamada da ferramenta segue a política.
- **Vai além do cartão?** Em parte, e pouco. A chamada por nome, caminho, interpretador ou lançador é o cartão. O `ferramenta_de_pr_opaca` é leitura de grafia: para programa vindo de variável, há paridade, porque o `gh pr create` nessa forma já é recusado. Para programa vindo de `$(command -v …)` ou com curinga, a regra nova é mais estrita, porque o `gh pr create` nessas formas passa hoje. São cerca de 15 linhas, declaradas e testadas, e só apertam; não bloqueiam. Pela ordem do dono sobre trava que lê grafia, grafia nova daqui em diante vai a ideias, não a volta deste PR.

afrouxamento real: não. O diff do hook só acrescenta linhas, nenhuma recusa saiu nem mudou, o teto de custo e `tests/config.json` estão iguais, e nas sondas nada passou de recusado para livre.

### Leitura
- As guardas novas só rodam quando a linha cita a ferramenta ou traz uma palavra com `abrir`.
- O limite da proteção está dito no código e no PR: ela lê a grafia e não substitui permissão no servidor.
- 26 mutantes declarados em 4 specs, até 8 por arquivo, todos conferidos pelo CI. Os testes são de comportamento, pelo hook real.

## Achados
- A1 (recomendado) hooks/conformidade.py:4286 · Linha que só lê a ferramenta é recusada se o programa ou o script vem de variável: `"$PY" -m py_compile bin/forge-abrir-pr` e `python3 "$S" bin/forge-abrir-pr` passavam na base. Há paridade com o `gh pr create` citado, o PR declara, e o valor literal resolve.

## Parecer
Aprovado no head cd829776. O A1 não devolve o PR.
