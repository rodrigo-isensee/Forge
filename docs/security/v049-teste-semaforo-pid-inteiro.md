---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-pid-inteiro
commit: c802137aac17ac3189afa7088b39f60675edd897
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3689), semáforo de mentira do pre-push grava o pid inteiro (PR 1702)

Escopo lido: o diff contra a `develop` (66bf0d27) toca só `tests/test_pre_push_semaforo.py`, uma spec nova em `tests/mutantes/` e o fragmento do changelog. `.githooks/pre-push`, `hooks/`, `bin/`, `tests/config.json` e `tests/catraca.py` não mudam.

Afrouxamento real: não. Nenhuma asserção saiu; a leitura do pid ficou mais estrita.

Gatilhos: nenhum arquivo de gatilho no diff; parecer pedido porque o teste prova um controle do Forge (`.githooks/pre-push`)

- ci: c802137aac17ac3189afa7088b39f60675edd897 verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado.

**O teste segue provando que o pre-push encerra o semáforo?** Sim, nos dois caminhos. Mutei o hook numa cópia de rascunho, um caso por vez:

| Hook | Teste | Resultado |
|---|---|---|
| sem mudança | teto, teto no meio da gravação, parar o hook, conferência do pid, espera válida de 1 s | 5 de 5 passam |
| teto vencido sem encerrar nem esperar (`.githooks/pre-push:665` e `:667`) | os dois do teto | os dois caem, pelo prazo de 120 s: o semáforo vivo segura a saída do hook |
| teto vencido com KILL no lugar de TERM | teto no meio da gravação | cai na conferência do pid (arquivo ausente) |
| teto vencido com KILL no lugar de TERM | teto simples | passa, como esperado: o semáforo morre do mesmo jeito |
| `parar` sem encerrar o semáforo (`.githooks/pre-push:622`) | parar o hook | cai na conferência de processo vivo |

- **TERM preso no `roda`:** só adia o sinal até a troca de nome (`tests/test_pre_push_semaforo.py:41`). O sinal pendente vale ao ser solto, e o hook espera a morte (`.githooks/pre-push:667`). Não esconde semáforo vivo, porque `vivo` é conferido depois da saída do hook.
- **Alcance do TERM preso:** o hook do `roda` e os filhos dele o herdam. Nenhum teste que usa o `roda` manda TERM ao hook; o que manda (`test_parar_o_hook_encerra_o_semaforo`) lança o hook sem o prender, e assim segue provando a armadilha de sinal real.
- **`roda_com_espera`:** antes, pid ausente ou vazio contava como "não sobrou vivo"; agora é falha. Fecha um falso verde.

**Sobra processo se o hook for morto à força?** Sim, o semáforo, e já era assim antes deste PR: KILL não passa pela armadilha do hook. Medido com o hook do head morto por KILL:

| TERM no semáforo | Momento do KILL | Semáforo depois do KILL | Depois de um TERM direto nele |
|---|---|---|---|
| preso no início | pid já gravado | vivo | morre em até 0,5 s |
| preso no início | no meio da gravação (pausa de 3 s) | vivo | termina de gravar e morre |
| não preso | pid já gravado | vivo | morre em até 0,5 s |

O PR não aumenta essa sobra de forma relevante: o TERM só fica preso durante a gravação. No teste, a sobra tem fim próprio (o semáforo de mentira dorme 120 s ou 3 s e sai) e só ocorre se o teste já falhou ou estourou o prazo. Sem caminho de ataque: é processo do próprio usuário, em repositório descartável.

Limite das provas locais: no sandbox, o `/proc` é de outro namespace, e `vivo` dá erro em vez de "vivo" quando o processo existe. Por isso o caso de `parar` caiu por erro de leitura, e medi a morte à força só pelo sinal 0. No CI isso não se aplica.

CI do head (run 51507098708): suíte 10 de 10, instalação, mutação da spec do diff e catraca verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres. Não rodei a suíte inteira nem o `forge-mutante`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais em cópia de rascunho. Na leitura, o diff não traz credencial nem configuração; não rodei varredura de segredos local.
