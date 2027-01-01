---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pesado-flock-com-prazo
commit: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, trava interna da fila pesada com prazo (E900.1376, PR 2041)

## Achados
- A1 (recomendado) docs/hooks.md:14 · a coluna de bloqueio do `pesado` diz "nunca" e que no teto segue com aviso; com este PR a tarefa pesada comum também é recusada (saída 2) quando a trava interna fica presa além do prazo. Falta citar esse caso na linha.

## Parecer
Aprovado. O diff faz o que a etapa E900.1364 pede e só mexe no hook `pesado`; `hook.trava()` e `_maquina.trava()` seguem iguais para os outros hooks.

- **Prazo somado:** `fim_da_espera` conta uma vez por hook, e a senha e as duas travas dividem o mesmo fim: 240 s da fila mais 5 s de folga, 245 s contra os 300 s do `hooks.json`. Sobram 55 s para a partida e a saída do processo.
- **Máquina cheia:** com load1 perto de 40, 12 e depois 24 hooks reais ao mesmo tempo, prazo da fila de 10 s: em cada rodada um pegou a vez, os outros seguiram com o aviso de sempre em 11 s, e nenhum foi recusado pela trava interna.
- **Recusa (decisão 10):** trava da máquina presa por outro processo, prazo da fila 0: saída 2 em 5,19 s, com o motivo e o caminho. No `--rodada`, a saída é a de "sem a vez", coberta por teste. A recusa tira a senha da fila pelo `finally`.
- **Leitura da decisão 10:** "recusar na hora" foi aplicada como recusar ao fim do prazo, e não na primeira tentativa. É o que a etapa e o brief pedem, e recusar na primeira tentativa barraria a disputa normal de instantes entre hooks.
- **Soltar a vez:** o comando já rodou, então não há o que recusar. Medido nos três eventos: saída 0 em 7,1 a 7,2 s, abaixo do limite de 10 s, com aviso. Pela leitura do código anterior, o hook esperava sem prazo até o limite do runtime, e a vez também ficava presa, sem aviso.
- **Tamanho:** 65 linhas tocadas no hook, um comportamento só; 16 mutantes declarados, com o job de mutação do CI verde.

afrouxamento real: não. A tarefa comum que rodava sem a vez depois de o runtime encerrar o hook passa a ser recusada, o que aperta o controle; ao soltar, a vez presa cai como já caía, com o fim da sessão ou em 20 minutos.

- ci: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d verde

Local, com pasta pessoal de teste: `python3 -m unittest -q tests.test_pesado_fila`, 20 testes, OK. A suíte inteira e a mutação são as do CI.
