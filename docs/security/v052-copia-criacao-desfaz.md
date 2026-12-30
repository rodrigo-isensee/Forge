---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: a29105be75a0744108e4e84ac9febdd40a498777
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1262 (PR 2010, volta 4)

Aprovado. O A5 e o A6 fecharam, conferidos com as mesmas sondas da volta 3. Há um achado novo, recomendado e não explorável (A7), só em pasta com nome incomum.

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Delta lido: `bin/forge-copia`, uma linha, de `0463cbc284cde191867a02c1a6d3468ca0a8158e` a `a29105be75a0744108e4e84ac9febdd40a498777`, com o teste e a spec de mutação dele.

- ci: a29105be75a0744108e4e84ac9febdd40a498777 verde

## Achados
- A7 (recomendado) bin/forge-copia:235 · não explorável: reproduzido: se o nome da pasta atual termina em quebra de linha, o caminho montado perde essa quebra e pode apontar o hook de outra pasta; o git usa o da pasta certa. A volta 3 acertava.
- A4 (recomendado) bin/forge-copia:414 · não explorável: segue como na volta 2, na etapa E900.1030; o delta não toca o desfazer.

## Sondas

## Detalhe dos achados
- **A5 fechado** (`bin/forge-copia:235`). Com `core.hooksPath=/dev/null`, a volta 3 sai 1 e a volta 4 sai 0 e cria a cópia, como o git. Teste: `test_com_os_hooks_desligados_a_copia_nasce_como_no_git`.
- **A6 fechado** (mesma linha). O hook que é link recebe em `$0` o nome `post-checkout`, como no git. Teste: `test_o_hook_que_e_um_link_recebe_o_proprio_nome`.
- **A7, severidade informativa.** Esforço P. Dono: autor do `bin/forge-copia`.
  - Causa: a substituição de comando do shell descarta as quebras de linha do fim, e a pasta atual é o começo do caminho.
  - Não é explorável: depende de um nome de pasta que não surge no uso normal, e quem o prepara já escolhe o hook da pasta certa.
  - Correção mínima, ensaiada, com o resultado do git: `*) p=$(pwd -P; echo /); h=${p%??}/$h;; esac`.

## Respostas às perguntas
1. **O caminho montado faz rodar arquivo que o git não rodaria?** Só no caso do A7. Nos demais testados, rodou o mesmo arquivo que no `git worktree add`, ou nenhum: chamada da raiz, de subpasta e por link; `PWD` do ambiente apontando outra pasta; caminho relativo e absoluto; nomes com espaço e caracteres especiais; `GIT_DIR` relativo no ambiente; configuração própria da worktree.
2. **O hook que recusa ainda barra?** Sim: saída diferente de zero desfaz a criação.
3. **O teste ainda imprime valores do ambiente?** Não. Com falhas provocadas e um valor sentinela no ambiente, as mensagens não trouxeram valor nenhum.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu e nenhuma regra protegida mudou; com os hooks desligados pela configuração, nenhum hook roda, como no git. Risco: nenhum controle mais fraco.

## Provas
- `tests.test_copia_criacao_desfaz` na cópia de revisão: 47 testes, `OK`.
- Sondas da volta 3 repetidas e sondas novas do caminho montado, só em repositórios fictícios.
- Suíte e mutação: verdes no CI do commit revisado; só segue pendente o status que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e o teste do diff. Suíte e mutação só no CI.
