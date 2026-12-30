---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1211 (PR 2010, volta 2)

Delta lido, por `forge-check parecer delta`: de `d3215c50fef5415bbdcff381852c8278fc06a691` a `c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852`, 6 arquivos (`bin/forge-copia`, quatro specs de mutantes e `tests/test_copia_criacao_desfaz.py`). O parecer anterior, aprovado, está no commit `b0b9db6c0`.

## Achados
- A3 (recomendado) bin/forge-copia:379 · continua dos pareceres anteriores e não barra: destino com pastas intermediárias que não existiam; a parada tira só a última, e as de cima ficam, vazias. O corpo do PR declara isso.
- A4 (recomendado) bin/forge-copia:553 · com os hooks ligados pela pasta relativa .githooks, o post-checkout da criação passa a ser o do commit da branch nova; antes era o do checkout de origem. O corpo do PR não diz. Declare a troca, ou use nesse passo a pasta de hooks da origem.

## Parecer
Aprovado. O delta não trouxe bloqueante.

afrouxamento real: não. Nenhuma recusa nem conferência da fábrica ficou mais fraca, e o desfazer apaga por uma prova mais estreita que a anterior. O A4 muda qual código roda na criação, não um controle: nem a fábrica nem o modelo dos projetos têm `post-checkout`, o `git switch` comum já roda o hook da branch de destino, e o clone de revisão, que é a proteção para código de outra pessoa, segue sem ligar os hooks.

**A criação em dois passos.** O primeiro passo cria o registro sem os arquivos, com o sinal adiado, e só a saída 0 dele marca o registro e o conteúdo como desta chamada. O segundo grava os arquivos, e a parada nele não faz o git apagar o registro. Se a leitura do registro falhar, nada é apagado: erra para o lado seguro.

**A prova de posse em cada momento.** A tabela do corpo do PR confere com o código. Com registro de caminho relativo, que a suíte não cobre, a parada nos dois passos e na instalação e o hook que reprova também se desfazem inteiros, e repetir a criação funciona. O limite que o parecer anterior aceitou, a worktree de outro na mesma branch e no mesmo destino, fechou: ela agora fica, com teste.

**O hook `post-checkout`.** Comparei o código anterior e este em repositórios de mentira:

| O que o hook vê | Antes | Agora |
|---|---|---|
| HEAD anterior | zeros | o commit da branch |
| `GIT_DIR` e `GIT_WORK_TREE` | ausentes | definidos |
| `git -C <outro repositório>` dentro do hook | responde pelo outro | responde pela cópia nova |
| Hooks na pasta relativa `.githooks` | roda o do checkout de origem | roda o da branch nova (A4) |

Quem depende disso: ninguém achado. A busca por `post-checkout` em todos os arquivos versionados só traz testes, pareceres e a lista de nomes de hook do `hooks/conformidade.py`; a fábrica versiona `commit-msg` e `pre-push`, e o modelo dos projetos, só `pre-push`. Nada lê a mensagem do git que mudou. As três primeiras linhas estão cobertas pelo que o corpo do PR declara. Projeto que tenha criado um `post-checkout` próprio não é verificável daqui.

**Os testes novos provam o conserto.** Os dois dos achados da volta, na classe `GitAindaCriando`, falham com o `bin/forge-copia` de antes e passam neste head. No Ctrl-C, a primeira repetição mostra a sobra; as seguintes falham porque ela ocupa o destino. O teste do `GIT_DIR` herdado passa nos dois: guarda o passo novo, não um defeito antigo.

**Tamanho.** 136 adições e 10 remoções em `bin/forge-copia`: 146 linhas, dentro do teto.

**Develop de hoje.** Trazer `d90c6f763d1f48b901024f106dec59d053b38dc2` não dá conflito (`git merge-tree`).

**Provas**
- `python3 -m unittest -q tests.test_copia_criacao_desfaz`: 40 testes, OK.
- Sondas em pasta temporária: argumentos e ambiente do hook, hooks ligados pela própria ferramenta, checkout esparso (igual antes e agora) e registro relativo.
- CI deste head: suíte, instalação, mutação das specs do diff e catraca verdes; pendente só a bateria, que espera o parecer.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852 verde
