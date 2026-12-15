---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-mapa
commit: 4b12c2200bb1075d6da369baa36f3da6ede54873
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1496, FORGE-TESTES-SEM-MAPA, E1.2241)

Gatilhos: arquivo sensível da catraca (bin/forge-testes), controle que decide quais testes rodam (consumido pelo forge-mutante da CI)

## Resumo
O que confere:
- ALTERA_O_MAPA segue na suíte completa, com ou sem outro caminho junto (`bin/forge-testes:407`), inclusive com `./bin/../bin/forge-testes` e `bin//forge-testes`, que a normalização leva ao mesmo nome.
- O módulo de teste apagado, da raiz ou de pacote, segue na completa (`bin/forge-testes:417`).
- O plano do diff não mudou. Sem caminho pedido, `planejar` é chamado sem a lista (`bin/forge-testes:1649`). Com um commit que só toca LICENSE, `--listar --base HEAD~1` dá a suíte completa. O `scripts/conferir-reversao.py` não passa caminhos e o pre-push usa `--afetados`; nenhum dos dois é afetado.
- No forge-mutante, o efeito só reduz os testes do mutante que mata (`bin/forge-mutante:1835`): menos teste dá mais sobrevivente, ou seja, rc 1, e isso falha fechado. Quando nenhum teste fica nos módulos do plano, ou o plano é "nada a rodar", vale a lista declarada inteira.
- CI do head: 23 checks verdes; só `bateria (espera parecer)` está pendente.

O que reprova:
- O diretório pedido se faz passar por "sem mapa" e tira da execução tudo o que deveria rodar (A1).

## Achados
- A1 (bloqueante) bin/forge-testes:417 · diretório pedido (`bin`, `bin/`, `.`) cai em sem_mapa: "nada a rodar" e rc 0, antes suíte completa; `bin` contém o próprio script (ALTERA_O_MAPA) e a decisão dá rc 0 só a quem pede arquivo
- A2 (recomendado) bin/forge-mutante:1835 · não explorável: o equivalente nunca conta como prova no --cobertura (bin/forge-mutante:934); limitar corta também os testes do equivalente e do par sozinho, e com o PR isso alcança o diff com caminho sem mapa. Cartão: não limitar esses dois

## Sondas
- S1 · python3 -I bin/forge-testes --listar -- bin · espera: suíte completa (bin sem mapa), como na base 614739fa · obtido: "nada a rodar (nenhum teste para os caminhos pedidos)", rc 0
- S2 · python3 -I bin/forge-testes bin (sem --listar) · espera: suíte completa ou rc diferente de 0 · obtido: rc 0, nenhum teste rodou
- S3 · python3 -I bin/forge-testes --listar -- . · espera: suíte completa (. sem mapa), como na base 614739fa · obtido: "nada a rodar (nenhum teste para os caminhos pedidos)", rc 0

## Detalhe dos achados
**A1.** Evidência: `bin/forge-testes:417-422`. O caminho pedido passa por `caminhos_pedidos` (`bin/forge-testes:390`), que normaliza mas não expande diretório. `bin`, `bin/`, `tests` e `.` não casam com o MAPA nem com a convenção e entram em `sem_mapa`. Na base 614739fa, os mesmos pedidos davam a suíte completa (conferido numa cópia da base). Caminho do problema: o autor (agente) pede `forge-testes bin` ou `forge-testes .` como prova local dos testes do seu trabalho e recebe rc 0 sem nenhum teste rodado. O diretório cobre `bin/forge-testes`, que pela decisão segue na completa. A CI do PR roda a suíte inteira, então o defeito não chega à develop sozinho, mas a prova local fica verde e falsa. Severidade baixa, porém o defeito está provado contra o requisito do cartão. Correção mínima: em `planejar`, mandar à completa também o caminho que é diretório existente na raiz, inclusive `.`. Por exemplo, acrescentar `or (raiz / caminho).is_dir()` à condição da linha 417. Junto vêm um teste em `tests/test_testes_tocados.py` com `bin`, `bin/` e `.` e o mutante dessa guarda na spec `tests/mutantes/v049-testes-sem-mapa.json`. Esforço P. Dono: tech-lead (autor da E1.2229).

**A2.** Evidência: `bin/forge-mutante:1815` (modulos_listados), `bin/forge-mutante:1835` (limitar) e `bin/forge-mutante:1587`, onde os testes que passam confirmam o equivalente. Sonda local: com os caminhos LICENSE e bin/forge-mutante, `modulos_listados` dá 13 módulos, quando antes dava o conjunto vazio, e um mutante com teste em `test_prepush` perde esse teste. Para o mutante que mata, isso falha fechado. Para o declarado equivalente com `testes` e para a conferência "cada par sozinho sobrevive", menos teste afrouxa a conferência. O mecanismo é anterior (H5) e está fora do delta. Não explorável: o equivalente não conta como cobertura (`bin/forge-mutante:934`, rc 1 em `bin/forge-mutante:1423`), e o par que morreria sozinho já tem teste próprio. Correção: em `limitar`, devolver o mutante inteiro quando ele tem `equivalente` ou mais de uma troca. Esforço P. Dono: tech-lead, num cartão próprio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com sondas locais de `--listar` na cabeça e numa cópia da base 614739fa, mais a carga de `modulos_listados` e `limitar` sem rodar mutante. Faltam no ambiente: o varredor de segredos, o SAST e os linters de workflow. A lacuna não pesa aqui, porque o diff não toca workflow nem segredo.
