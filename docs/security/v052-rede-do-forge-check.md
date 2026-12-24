---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 35f9e2363935a76f464d23892fe5a53f8c535485
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, rede do forge-check (E900.61, PR 1743), 2.ª rodada

- ci: 35f9e2363935a76f464d23892fe5a53f8c535485 verde

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`), uso de credencial

## Achados

## Sondas

## Parecer
Aprovado. Os dois achados da rodada anterior fecharam e não há achado novo.

afrouxamento real: não. O PR só tira poder da config da cópia e fecha transportes que a base aceitava. Nenhuma guarda, teste ou invariante sai; o mapa de testes só ganha entradas. O rótulo que a catraca pede vem do arquivo protegido.

**Delta lido:** `9ec3012202f1bac08e017c5f3ea83c501211e186` até este commit, inteiro.
- `bin/forge-check` e `bin/forge_pareceres.py`: só docstring e comentário. Comparei a árvore sintática dos dois commits sem eles, e é igual.
- `bin/forge-testes`: uma entrada a mais no mapa, para o teste que passou a copiar o módulo da rede.
- `tests/test_brief_forma_aceita.py`: um arquivo a mais na cópia de teste. Nenhum caso nem asserção mudou.
- `changelog.d/v052-rede-do-forge-check.md`: uma frase a mais.
- As três specs de mutante não mudaram. O resto do intervalo são os pareceres da rodada anterior.

**Achados anteriores:**
- A1, fechado: `tests/test_brief_forma_aceita.py:159` copia também o `forge_pareceres.py`, e o caso 7 passa aqui e no CI. O código segue parando quando o módulo falta, que é a falha fechada certa.
- A2, fechado: `changelog.d/v052-rede-do-forge-check.md:2` diz quais endereços deixam de funcionar, que isso vale também para os do usuário, que a falha sai sem aviso e o que usar no lugar.

**O que vale da rodada anterior:** como o código que executa é o mesmo, as sondas feitas no `9ec3012202f1bac08e017c5f3ea83c501211e186` valem para este commit e não foram refeitas. As respostas às três perguntas do pedido continuam:
- nenhum meio de execução definido na cópia foi encontrado valendo em `ls-remote` ou `fetch`;
- `url.*`, `http.*` e proxy da cópia não seguram o PR: o comportamento é o da base, e o texto do PR o declara;
- recusar os outros transportes quebra um uso raro, agora escrito no changelog; é aceitável.

**Testes rodados aqui:** `tests.test_brief_forma_aceita`, `tests.test_git_neutro.RedeDoUsuario` e `tests.test_forge_pareceres`: 268 testes, OK.

**CI deste commit:** as dez partes da suíte, a mutação das três specs, a instalação e a bateria verdes. Pendentes só as esperas do parecer e do rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, comparação da árvore sintática e testes do diff. Lacuna que segue: as sondas foram feitas só com git 2.53.0.
