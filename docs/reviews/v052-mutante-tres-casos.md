---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: 874f360323b690cb1877b10fdd7db7c357fbf14e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: três recusas da ferramenta de mutação que não são falha de teste (PR 2027, E900.1271, volta 1)

Delta lido: a15eb834e0969963fc61695a4027a561afcac493..874f360323b690cb1877b10fdd7db7c357fbf14e, pelo `forge-check parecer delta`. O resto do PR segue como aprovado na primeira rodada.

## Achados
- A1 (recomendado) bin/forge-mutante:1041 · reproduzido: duas linhas vizinhas mudadas no mesmo trecho do diff, ambas com `if m`, e só a segunda perde a condição: a isenta da primeira, que ficou, passa (rc 0) e a da segunda é recusada (rc 1). O PR declara o limite; a ajuda e o changelog, não.

## Parecer
Aprovado, sem bloqueante.

- **Ocorrência apagada:** o A1 da rodada anterior está resolvido quando as cópias ficam em trechos separados do diff. A ordem é: a que o diff tirou, a que ele só tocou, a primeira da base. Muda só a ocorrência apontada; a contagem de apagadas é a mesma.
- **O que resta (A1 de agora):** é a mesma classe do achado anterior, num caso mais estreito, e mantém a severidade: nenhum critério mudou. O motivo escrito continua obrigatório.
- **`tests/evals/`:** só `test_*.py` e `__init__.py` direto na pasta ficam isentos. Módulo comum, subpasta e nome fora do padrão voltam a ser cobrados. Os quatro arquivos de hoje cabem no padrão.
- **Teste antigo, linha 5 no lugar da 1:** legítimo. Na base, `aaa > 1` está nas linhas 1 e 5; a 1 foi editada para `aaa > 2` e a 5 saiu. A linha 1 era a resposta errada. Código de saída, cobertas e quantidade de apagadas não mudaram na asserção.
- **Testes e mutantes:** dois testes novos e seis mutantes em `tests/mutantes/v052-mutante-tres-casos-2.json`: cinco da escolha da ocorrência e um da pasta. Os três mutantes antigos que mudaram só acompanham o texto novo das mesmas guardas.

afrouxamento real: sim. O PR segue exigindo menos nos três casos que o dono autorizou em 30/12, item 1, e o rótulo é necessário. O delta não afrouxa nada a mais: aperta a pasta de avaliações e a escolha da ocorrência.

## Provas
- `python3 -m unittest tests.test_mutante_tres_casos`: 11 testes, OK.
- `python3 -m unittest` do teste antigo que mudou e do teste do mutante realinhado, em `tests.test_forge_mutante.Cobertura`: 2 testes, OK. A classe inteira não terminou em 165 s na máquina carregada; vale a do CI.
- `forge-mutante --cobertura --base a15eb834e0969963fc61695a4027a561afcac493`: rc 0, toda condição mudada coberta.
- Sondas próprias, versão aprovada contra a nova: sete cenários de condição repetida e nove caminhos na pasta de avaliações. As diferenças ficaram no que o delta declara.
- Suíte e mutação do diff: as do CI, sem refazer.

- ci: 874f360323b690cb1877b10fdd7db7c357fbf14e verde
