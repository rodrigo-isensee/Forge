---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-status-conta-cartoes
commit: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a linha da versão no status conta cartões (E900.1189, PR 2019)

## Sondas

## Parecer
Aprovado, sem achados. A linha `contador da versão` do `forge-check status` passa a dar o mesmo número do `forge-contador --quadro`, como pede a ordem do dono de 30/12.

- Número no quadro real, com a develop em `6cfa03ff01fefebadf907e0fa4762364c83f52ce`: o status diz `0.51.4: 2 de 20`, igual à primeira linha do contador com o quadro. Sem o quadro, o contador diz `0.51.4: 11 de 20`, que era o que o status mostrava.
- Raiz do quadro: é a certa. `bin/forge_estado.py:206` usa o `ctx["pedidos"]`, a mesma raiz de `raiz_dos_pedidos` que a linha das decisões abertas já lê; na fábrica ela cai na pasta guardada, onde está o quadro em uso.
- Sem quadro: a linha é a de antes. Executado com a raiz inexistente, com nome longo demais e com `KANBAN.md` sendo uma pasta: nos três, `11 de 20`, sem erro.
- Quadro ilegível (não é UTF-8): a função levanta a falha tratada do status, com o motivo, e não mostra um número errado. Quadro vazio: `0 de 20`.
- Prazo de 8 s do hook de estado: cabe. O `forge-check status` inteiro levou 4,7, 6,4 e 3,9 s em 3 rodadas, com a máquina carregada (carga 20). O contador sozinho, em 4 rodadas alternadas, levou de 0,64 a 1,01 s com o quadro e de 0,59 a 0,92 s sem ele; a maior diferença num par foi de 0,39 s. A folga medida foi de 1,6 s no pior caso. Se o prazo estourar, o hook manda rodar o status, sem inventar número.
- Consumidores da linha: o hook de estado só repete o texto, e o formato não mudou. A busca em `bin/`, `hooks/`, `agents/` e `skills/` não achou outro leitor dela.
- Testes: `tests.test_forge_status_estado` e `tests.test_status_conta_cartoes` rodados neste head, 28 testes, OK. O teste novo cobre os dois ramos, com e sem quadro, e compara com a saída do próprio contador.
- Mutantes: a spec `tests/mutantes/v052-status-conta-cartoes.json` cobre os dois lados da condição de `bin/forge_estado.py:208` e passou no CI; não foi rodada à mão.
- Tamanho: 5 linhas de código e um comportamento só. Há fragmento em `changelog.d/` e critério de reversão no PR.
- Develop em `6cfa03ff01fefebadf907e0fa4762364c83f52ce`: é a base da branch, sem nada a trazer.

- afrouxamento real: não

Motivo: o status só informa. Nenhuma recusa, portão ou parecer exigido muda; o corte da versão já conta cartões pelo contador, fora deste diff.

- ci: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba verde
