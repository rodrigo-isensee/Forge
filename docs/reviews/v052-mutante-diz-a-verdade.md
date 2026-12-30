---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 7c3230e41007182ffc474f9cc80f0faec60a5200
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052 (E900.976, PR 1989)

## Achados
- A1 (bloqueante) bin/forge-mutante:1679 · Com --base e várias trocas, o controle roda os testes inteiros e o mutante, só os do diff. Teste do diff que já falha sem os de fora passa no controle e conta como morte: `morreu`, rc 0. Na base da branch: `controle vermelho`, rc 2. Reproduzido.
- A2 (recomendado) bin/forge-mutante:913 · A leitura da condição editada pode pedir isenta a mais num hunk com várias condições novas. Erra só para o lado estrito. Reproduzido; o caso vai no relatório.

## Sondas
- S1 · --base, duas trocas, testes [do diff, de fora]; o do diff só passa com o módulo de fora carregado e não lê o arquivo mutado · espera: controle vermelho, rc 2 (como na base) · obtido: morreu, rc 0

## Parecer
Reprovado por um defeito só (A1), numa parte do conserto do corte do `--base`. O resto está certo.

**A1.** O conserto passou o controle do mutante de várias trocas para os testes inteiros, e a morte continua medida nos testes do diff. O controle deixou de provar que os testes que matam passam sem a troca. Na sonda, o teste do diff depende de um efeito da carga do outro módulo declarado: falha sozinho com ou sem a troca, e a ferramenta diz `morreu`. A conferência de cada par sozinho não pega o caso, porque também roda os testes inteiros. O mutante de uma troca só, na mesma sonda, segue com `controle vermelho`. O caso é incomum e só existe na rodada dirigida, que a entrega já recusa como prova; mesmo assim é uma prova falsa que a base não dava, o contrário do objetivo do PR. Sugestão: quando as duas listas diferem, exigir o controle verde nas duas (a do diff e a inteira), com teste do caso e mutante declarado.

**Consertos, um a um:**
- Conta de prontos: contada antes de encerrar; faz só o pedido.
- Sinal antes da rodada: o desenho aguenta mais de uma thread. O tratador vale para o processo e roda na thread principal; o sinal é anotado e reemitido dentro do `try` que limpa. Sonda com processo real, três threads ociosas a mais e 45 sinais (SIGTERM, SIGHUP e SIGINT) em instantes variados: 45 saídas com motivo, código certo e pasta limpa; na base, 23 das 45 saíram sem o motivo e 11 deixaram a pasta. O Ctrl-C ignorado por quem chamou segue ignorado (teste do PR).
- Corte do `--base`: o equivalente roda inteiro, como pedido. A parte das várias trocas vai além do item da lista e é onde está o A1.
- Log de prova vazio ou cortado: segue recusado, agora com a orientação; o de outra branch não manda apagar.
- Condição editada: só fica mais estrita; ver A2.

**Teste antigo e specs.** O teste que mudou de caso e de nome segue provando que a rodada dirigida sai verde, que a entrega a recusa e que a spec inteira reprova; o caso anterior, o equivalente falso, tem teste próprio no arquivo novo. As quatro specs acertadas mantêm a guarda e o efeito da troca; a que passou de `if False:` para `if True:` acompanha a condição invertida.

afrouxamento real: sim, enquanto o A1 existir: no mutante de várias trocas com `--base`, o controle aceita o que a base recusava. Nos outros quatro consertos e no equivalente, nenhum controle fica mais fraco.

Testes rodados aqui: `tests.test_mutante_diz_a_verdade` e o teste antigo que mudou, 17 testes, OK. Suíte e mutação são as do CI, verdes no head.

- ci: 7c3230e41007182ffc474f9cc80f0faec60a5200 verde
