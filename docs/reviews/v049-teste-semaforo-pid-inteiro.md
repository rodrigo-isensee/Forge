---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-pid-inteiro
commit: c802137aac17ac3189afa7088b39f60675edd897
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-teste-semaforo-pid-inteiro (E1.3688, PR 1702)

## Parecer
Aprovado, sem achados. O diff toca só o teste, a spec de mutante e o fragmento do changelog; o `.githooks/pre-push` não muda.

- ci: c802137aac17ac3189afa7088b39f60675edd897 verde

Lido em `gh pr checks 1702`: concluídos e verdes, com `bateria (espera parecer)` pendente, que depende deste parecer.

## Perguntas do brief
- **Prender o TERM no hook lançado pelo teste ainda prova o encerramento de verdade?** Sim. O bloqueio adia a entrega do sinal, não o descarta: o TERM do hook fica pendente e mata o semáforo quando ele o solta, depois da troca de nome. Quem não recebe o TERM segue para o `time.sleep(120)`: ou o teste o acha vivo, ou o `wait` do hook estoura o prazo de 120 s do `roda`. Nos dois casos o teste cai. O caminho em que o próprio hook recebe TERM (`test_parar_o_hook_encerra_o_semaforo`) usa `Popen` sem o bloqueio, então o `trap` do hook segue exercitado.
- **O `roda_com_espera` deve reprovar pid ausente?** Sim. Antes, a falta do pid virava `vivo = False`, e o teste passava sem saber se havia órfão. Com o TERM preso até a gravação, nenhum encerramento correto deixa o arquivo ausente, e a falta passa a indicar defeito.
- **Há afrouxamento real?** Não. Nenhuma asserção saiu, não há `skip` nem repetição, e a conferência do pid ficou mais estrita (ausente, vazio, só a quebra de linha ou sem ela reprovam).

## O que foi conferido
- Causa e correção: o arquivo temporário com `os.replace` elimina a leitura parcial; o bloqueio herdado desde o hook cobre também a subida do Python, que a troca de nome sozinha deixaria descoberta.
- Módulo `tests.test_pre_push_semaforo` rodado nesta cópia: 19 testes, OK, 62 s.
- Mutante declarado em `tests/mutantes/v049-teste-semaforo-pid-inteiro.json` (`.githooks/pre-push:665`, TERM por KILL): morreu no job de mutação do CI deste head.
- O encerramento ao parar o hook já tem mutante declarado em `tests/mutantes/v048-semaforo-pre-push.json`.

## Limites desta revisão
- Não rodei mutante nesta máquina: o `forge-mutante` recusou todas as tentativas por carga. A prova do mutante declarado é a do CI.
- A queda sem o TERM em `.githooks/pre-push:665` foi concluída por leitura, não por execução.
- As três mutações à mão das guardas do próprio teste são relato do autor; não as refiz.
