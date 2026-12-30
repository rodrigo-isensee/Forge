---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor
commit: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, leitor das provas arquivadas (E900.1147, PR 2013)

**Veredito:** aprovado para a `develop`, com uma condição de versão: este corte e o corte 2 (E900.920) só saem juntos. Nenhum bloqueante; duas recomendações.

- afrouxamento real: sim, até o corte 2 entrar. O leitor passa a aceitar prova vinda da parte arquivada, e a guarda que protege as provas do pedido ainda não cobre a parte nem a linha de referência. Com os dois cortes juntos, a proteção volta a ser a de antes.

Gatilhos: controles do Forge (`bin/forge-check` e o módulo novo dele, caminhos protegidos pela catraca).

- ci: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb verde

## Achados
- A1 (recomendado) bin/forge-check:12976 · o corpo do PR diz que nada afrouxa, mas até o corte 2 a prova lida da parte fica sem a guarda que o pedido tem (reproduzido). Corrigir no corpo e no pedido do rótulo: afrouxamento real sim, provisório; versão só com os dois cortes.
- A2 (recomendado) bin/forge_check_provas.py:47 · não explorável: com o corte 2, a guarda já recusa a escrita (sondado no commit local dele). O leitor aceita decisão do dono dentro da parte, e o desenho diz que ela nunca sai do pedido. Recusar a parte que a tenha, até o corte 3.

## Sondas

## Detalhe dos achados
- **A1, severidade média, esforço P, dono: `tech-lead` (texto do PR) e quem promove a versão.** Só a sessão que coordena alcança o caso: o papel de desenvolvimento que sondei é recusado em `docs/pedidos/`, inclusive na pasta das partes. A `develop` não é a versão instalada nos projetos, então não há exposição enquanto a versão não sair sem o corte 2. Por isso não bloqueia. O conserto não muda o código deste PR.
- **A2, severidade baixa, esforço P, dono: `tech-lead`.** É segunda barreira. Os leitores de decisão que ficam só no pedido não veriam essa linha, e os que passam pelo leitor novo veriam: a resposta seria diferente entre eles.

## O que foi conferido
- **Parte trocada:** o sha256 e a contagem são conferidos sobre os mesmos bytes que viram texto (`bin/forge_check_provas.py:83-84`), sem segunda leitura do arquivo.
- **Parte fora da pasta:** o nome não aceita barra e tem de ser do próprio pedido (`bin/forge_check_provas.py:19` e `:64`); a pasta e o arquivo abrem sem seguir link, e o que não é arquivo regular recusa sem travar (`:28-35`).
- **Parte repetida, aninhada, em outra seção ou acima do teto:** recusa com o motivo (`:47`, `:77-80`, `:37` e `:89`).
- **Parte sem referência no pedido:** não conta como prova.
- **Quem lê e não consegue:** nenhum leitor do `bin/forge-check` troca a parte inválida por uma resposta mais permissiva. O selo recusa, a entrega sai com 2, e o parecer novo não usa o sha de reserva (`bin/forge-check:5134`). O leitor que só pula o pedido ilegível deixa de ancorar o parecer e avisa.
- **Sem linha de referência:** o texto volta igual, então os pedidos de hoje não mudam.

## O que fica aberto até os outros cortes
- **Corte 2:** a guarda da parte e da referência. No commit local b8f6c98dda7e1c70de7c633609a734d6fd2c7ca9, a escrita à mão da parte com prova, da parte com decisão e da referência é recusada (sondado). Isso não substitui a revisão do PR dele.
- **Parte 2 deste corte (E900.929):** os cinco leitores fora do `bin/forge-check` ainda leem só o pedido. O corte 3, que move as provas, só pode ser usado depois dela.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e as quatro specs de mutação do diff terminaram verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui rodaram `tests/test_provas_arquivadas.py` (24 testes, verdes) e as sondas próprias, com pedido de mentira em pasta descartável, comparando a base e o head.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
