---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: 126f4b82d34b16ecd5db0294eefeb47a984258a0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1906 (E1.4293)

Gatilhos: controles do Forge (o script de fechamento)

afrouxamento real: não. O ensaio só ganhou uma parada; a rodada real não muda, e os pareceres, o CI e a catraca seguem sendo conferidos nela. O `forge-check` falso de `tests/test_fechar.py` deixou de anotar só a leitura `criterios`; as chamadas do `gh` e do `forge-check pr` continuam anotadas e exigidas, e a leitura nova é provada com o `forge-check` real em `tests/test_fechar_dryrun_pedido.py`.

- ci: 126f4b82d34b16ecd5db0294eefeb47a984258a0 verde

## Resultado
Aprovado, com uma recomendação que não bloqueia. O valor do pedido não vira opção, caminho nem comando, e a recusa não muda o repositório nem a pasta de pedidos.

## O valor do pedido
Sondado no repositório temporário dos testes, com o `forge-check` real e sem rede.

| Entrada | Resultado |
|---|---|
| Traço no começo, na opção do pedido ou na da pasta | recusa na leitura dos argumentos, sem chamar o `forge-check` |
| Ponto, dois pontos, caminho relativo, absoluto ou com til | recusa pelo formato (`bin/forge-fechar:2529`), sem chamar o `forge-check` |
| Quebra de linha, retorno, escape de terminal, espaço, curinga, substituição de comando | recusa pelo formato; a mensagem mostra o valor com escape e nada é executado |
| Nome com `.md`, com outra caixa, ou link para fora da pasta de pedidos | o `forge-check` não abre o arquivo, e o ensaio recusa |
| 300, 5.000 e 100.000 caracteres | sai com 1 na criação do log, como antes do PR, sem chamar o `forge-check` |
| Pedido que existe | segue até o passo 7 |

- O valor vai sempre entre aspas ao `forge-check`, e a branch só chega a ele quando é igual ao pedido já aceito pelo formato.
- O `forge-check` usado é o que o script já conferiu com a develop (`bin/forge-fechar:753-758`), antes desta leitura.

## O que o ensaio escreve
- Comparei todos os arquivos do ambiente temporário antes e depois de cada caso. Na recusa muda só o log do próprio script, que já existia e fica na pasta de logs. Sem a branch local, a recusa vem antes de criá-la.
- As duas leituras novas (`criterios` e `parecer pedido`) não gravam nada: o resultado que o hook lê é gravado só pelo `forge-check pr`, que o ensaio não chama.
- O "sem escrever nada" da documentação vale para o repositório e os pedidos; o log fica fora dessa frase.

## Achados
- A1 (recomendado) bin/forge-fechar:2533 · não explorável: a resposta do `forge-check` é lida por trecho solto em qualquer ponto do texto, então o ensaio pode errar para os dois lados em casos raros. A rodada real não usa essa leitura. Correção: casar só a linha do pedido, desde o começo dela. Dono: tech-lead.

## Sondas

## Detalhe dos achados
- A1: severidade informativa, esforço P. Reproduzido nos dois sentidos: um pedido válido cujo critério cita a frase do erro é recusado, e uma pasta de pedidos recusada pelo `forge-check` pode passar no ensaio. Não há ganho para ninguém: os valores são de quem roda o comando, e no segundo caso a rodada real parou no passo 1, sem abrir nem mesclar nada.

## Riscos aceitos e ferramentas
Nenhum risco aceito foi pedido nem usado.
- CI do head `126f4b82`, por `gh pr checks 1906`: suíte, instalação, mutação da spec do PR e catraca verdes; só `bateria (espera parecer)` está pendente.
- Rodei localmente só `tests/test_fechar_dryrun_pedido.py` (14 testes, OK) e as sondas acima.
- Os dois limites que o corpo do PR declara (pedido de outra branch e item antigo sem arquivo) não enfraquecem controle: a rodada real lê os pareceres.
- Não verificado: nenhum ensaio nem fechamento rodou em repositório real com este código.
