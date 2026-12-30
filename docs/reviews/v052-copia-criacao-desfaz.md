---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: a29105be75a0744108e4e84ac9febdd40a498777
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1260 (PR 2010, volta 4)

Delta lido, por `forge-check parecer delta`: de `0463cbc284cde191867a02c1a6d3468ca0a8158e` a `a29105be75a0744108e4e84ac9febdd40a498777`, 3 arquivos (`bin/forge-copia`, uma linha; `tests/mutantes/v052-copia-criacao-desfaz-4.json`; `tests/test_copia_criacao_desfaz.py`). O parecer anterior, aprovado, está no commit `b98808d48`.

## Achados
- A3 (recomendado) bin/forge-copia:379 · continua dos pareceres anteriores e não barra: destino com pastas intermediárias que não existiam; a parada tira só a última, e as de cima ficam, vazias. O corpo do PR declara isso; fica para a E900.1030.
- A5 (recomendado) bin/forge-copia:235 · continua do parecer anterior e não barra: do git 2.54 em diante, o hook declarado na config (`hook.<nome>.command`) para o post-checkout não roda na criação por worktree. O corpo do PR declara isso; fica para a E900.1030.

## Parecer
Aprovado. O delta não trouxe bloqueante.

afrouxamento real: não. O hook que o git rodaria continua a rodar, e o que reprova segue barrando a criação. Com os hooks desligados, o git também não roda nenhum: a criação só deixou de falhar por engano.

**A linha do caminho do hook.** Comparei o `git worktree add` puro com este head em repositório de mentira, com 11 valores de `core.hooksPath` e 4 pastas de chamada (raiz, subpasta, link para a subpasta e outra worktree): 44 casos. Nos 44, o código de saída é o mesmo e roda o mesmo hook, ou nenhum, com os mesmos argumentos, pasta, arquivos, `PATH` e variáveis `GIT_*`.

| `core.hooksPath` | Este head e o git | Código anterior e o git |
|---|---|---|
| absoluto, ou com `~` | igual | igual |
| absoluto que passa por um link | igual | `$0` diferente |
| `/dev/null` | igual, sem hook | a criação falhava |
| pasta vazia, inexistente, valor vazio ou hook sem execução | igual, sem hook | igual |
| relativo ou padrão, da raiz ou de outra worktree | igual | igual, salvo `$0` com `../` |
| relativo ou padrão, da subpasta ou do link para ela | mesmo arquivo; `$0` traz `sub/../` no meio | igual, salvo `$0` com `../` |

A última linha é a única diferença, só no texto do `$0`: a pasta existe, o caminho leva ao mesmo arquivo e o nome final é o mesmo. O corpo do PR a declara. Não barra.

**Os testes novos falham sem o conserto.** Com `bin/forge-copia` de `0463cbc28`, `test_com_os_hooks_desligados_a_copia_nasce_como_no_git` falha (sai 1, `Invalid path '/dev/null/post-checkout'`) e `test_o_hook_que_e_um_link_recebe_o_proprio_nome` falha nas duas formas do caminho (`nome despacho`).

**O teste de comparação não imprime mais os valores.** Com um valor-canário no ambiente e uma diferença plantada no que o hook recebe, o teste anterior falha e mostra o canário; o deste head também falha, mas mostra só os nomes das variáveis (`GIT_CANARIO`, `GIT_PREFIX`).

**Tamanho.** 140 adições e 10 remoções em `bin/forge-copia`: 150 linhas, no teto.

**Develop de hoje.** Trazer `39ed8b27e8a119f590bde30b9298a324d00798a0` não dá conflito (`git merge-tree`).

**Provas**
- `python3 -m unittest -q tests.test_copia_criacao_desfaz`: 47 testes, OK.
- CI deste head: suíte, instalação, mutação das specs do diff e catraca verdes; pendente só a bateria, que espera o parecer.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: a29105be75a0744108e4e84ac9febdd40a498777 verde
