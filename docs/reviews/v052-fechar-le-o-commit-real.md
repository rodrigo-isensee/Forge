---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-le-o-commit-real
commit: 4101cdcd75475eaa1bc68251ba821147feccae0d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o fechamento lê o commit como ele é (E900.1152, PR 2014)

## Parecer
**Aprovado, sem achados.** O passo 3b passa a perguntar pela lista fechada no commit que o servidor tem, sem seguir troca de objeto feita só na cópia local. É uma linha de código, um comportamento, e fica igual à leitura do `bin/forge_pareceres.py`.

afrouxamento real: não. Com a lista no servidor, o agregado agora roda também onde a troca local o escondia. No sentido contrário o passo deixa de rodar, mas ali nada era recusado (abaixo).

- ci: 4101cdcd75475eaa1bc68251ba821147feccae0d verde

Run 52781953026: as 10 partes da suíte, a instalação e a mutação das 2 specs do diff verdes.

### Lista que existe só na cópia local: perde alguma recusa?
Não. Antes, essa troca fazia o passo chamar o `parecer agregar`, que lê a lista por conta própria, na `develop` do servidor e sem seguir a troca. Sem a lista lá, ele sai dormente com código 0 e sem linhas (`cmd_parecer_agregar` e `lista_fechada`): o fechamento seguia do mesmo jeito. Conferido por leitura do código; o teste do caso usa um `forge-check` de brinquedo e prova só que o passo não é chamado.

### O mutante com o trecho trocado prova a mesma guarda?
Sim. Em `tests/mutantes/v0481-f1p2-c3-4.json` só o trecho procurado acompanha a linha nova. A troca aplicada (o passo roda sempre), a guarda e o teste que a pega são os mesmos, e a mutação dessa spec está verde no CI. A spec nova tira só a opção acrescentada e aponta os três testes com troca local.

### A opção nova passa pela função `git` do script?
Sim. A função pula as opções antes do subcomando e ainda reconhece o `cat-file`; a config que ela aplica a essa leitura não muda.

### Junta com o PR 2012?
Sim, sem conflito. A junção simulada (`git merge-tree`) de 7f42e85e39c7726bed863c933337026ea6b9bcec com este head saiu com código 0, e a linha deste PR fica inteira no resultado. Os dois mexem em partes distantes do `bin/forge-fechar`. Com a `develop` em 7c396915357fe4fa278d5a9c1d63d08b3e13b456 também não há conflito. A suíte do resultado juntado não foi rodada aqui.

### O que foi conferido
- `tests/test_fechar_le_o_commit_real.py` no head: 4 testes verdes aqui. Cada troca local é provada antes de valer como caso.
- `bin/forge-mutante --conferir` contra a base: o trecho de cada spec do diff está no lugar.
- A suíte completa e a mutação são as do CI; não foram rodadas aqui.
