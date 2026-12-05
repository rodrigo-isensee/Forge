---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 E1.523 (PR 1219, recibo do hook com o turno sem abertura do dono)

## Gatilhos
Gatilhos: controle do Forge (hooks/recibo.py, arquivo travado, hook Stop que devolve a fala do Jarvis), analisador de entrada (o transcrito).

## Verificação
- ci: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff verde
Runs do head `6db7d7bd`: CI 47534135329, Catraca 47534135625 e Obsoletas 47534135442, todos em `success`, com a suíte de 1 a 10 e o teto de pulados. O PR 1219 é rascunho, e o head dele (`ed7665c3`) só acrescenta os pareceres de review e de QA. Nesta máquina rodou só `LC_ALL=C.UTF-8 python3 -m unittest tests.test_hook_recibo`: 50 OK. Nenhum mutante rodou aqui.

## Resumo
Lido: o diff `181afe19..6db7d7bd`, que traz o trecho do dono em `hooks/recibo.py` (6d15e528: `abre_turno` virou `fecha_fala`), os testes R1 a R4 e G1 a G7 em `tests/test_hook_recibo.py`, a spec nova `tests/mutantes/v049-recibo-turno-sem-abertura.json`, M25 a M28 repontados com as duas `isentas` em `tests/mutantes/v048-recibo-contador-hook-4.json` e o fragmento do changelog. Também li `hooks/recibo.py` inteiro.

Afrouxa: não por intenção. Nenhuma regra com ID mudou, e o bloqueio continua com `R-CONFORMIDADE` e uma linha só. As duas condições removidas do `abre_turno` estão nas `isentas` com o motivo, e M25 a M28 apontam para testes que existem e passam. Nada sumiu calado. Mesmo assim o trecho enfraquece sem querer o item 1 do hook (agente sem recibo), como mostra o A1.

A nova fronteira do turno (hooks/recibo.py:55-58 e :92) é "texto do assistente sem `tool_use` seguido de registro que não é do assistente nem resultado". Por essa regra, também viram fronteira os registros de contabilidade que o cliente grava no transcrito sem nenhuma conversa: `queue-operation`, `system` (`informational`) e `attachment` de hook. Isso não depende de quem controla o transcrito: esses registros chegam sozinhos, sem relógio fixo, quando um agente de fundo termina ou quando o cliente avisa algo.

## Achados
- A1 (bloqueante) hooks/recibo.py:58 · fecha_fala usa como fronteira qualquer registro seguinte não-assistente sem resultado, até os de contabilidade (queue-operation, system): o agente sem recibo antes dele sai do turno e a volta some (S1, S3; a base volta), e o recibo partido gera volta falsa (S2)

## Sondas
- S1 · transcrito [dono, Bash forge-contador --quadro e resultado, Agent sem recibo, fala final com a linha, {"type":"queue-operation","operation":"enqueue"}] · espera: rc=2 "recibo (texto que abre" (a base 181afe19 dá rc=2) · obtido: rc=0, stderr vazio
- S2 · transcrito [dono, contador, texto "<linha>\n\nvou acionar", {"type":"system","subtype":"informational"}, Agent, resultado, fala final] · espera: rc=0 (recibo antes do agente; a base dá rc=0) · obtido: rc=2 "recibo (texto que abre"
- S3 · transcrito [dono, contador, Agent sem recibo, resultado, texto "conferindo", {"type":"system","subtype":"informational"}, contador c2, fala final] · espera: rc=2 "recibo (texto que abre" (a base dá rc=2) · obtido: rc=0, stderr vazio

## Detalhe dos achados
**A1.** Evidência: hooks/recibo.py:57-58 (`seguinte.get("type") != "assistant" and not blocos(seguinte, "tool_result")`) e :92 (o turno começa no `i + 1` da última fala fechada). As sondas usam os auxiliares de `tests/test_hook_recibo.py` numa subclasse fora da árvore e rodam o hook do head e o da base `181afe19`, no mesmo transcrito.

Caminho de ataque: o adversário do controle é o próprio Jarvis fora das ordens, que aciona um agente sem o recibo. O controle deixa de pegá-lo em dois casos.
- S1: um registro `queue-operation` grava-se depois da fala final e antes de o hook ler o transcrito. Basta um agente de fundo terminar nessa hora. A fala final vira fronteira, o turno fica sem nenhum registro do assistente, e o item 1 e o idioma dos textos do turno não medem nada.
- S3: um `system` chega entre um texto e a ferramenta seguinte. O turno recomeça ali e larga o agente acionado antes.

O caso inverso (S2) é uma volta falsa. Ela gasta a única volta do Stop (`stop_hook_active`) e treina o time a ignorar o aviso.

Medida local, só para dar ordem de grandeza. Nos últimos 400 transcritos das sessões do Forge nesta máquina, 358 de 8184 Stops têm `queue-operation` entre a fala final e o `stop_hook_summary`. Não dá para saber, pelo transcrito, se esse registro já estava gravado quando o hook leu. Houve também uma mensagem (texto e depois `tool_use` com o mesmo `message.id`) partida por um `system` `informational`, que é exatamente o desenho de S2.

Severidade: média. É regressão de um controle do Forge em relação à base: S1 e S3 voltam na `181afe19` e calam no head. Ninguém de fora ganha acesso, mas o controle deixa de fazer o que promete, e quem o dispara é o cliente, não o Jarvis.

Correção mínima (no trecho do dono): `seguinte` passa a ser o próximo registro de conversa, pulando os de contabilidade. Conta como conversa o registro com `type` `assistant` ou `user`, ou `attachment` com `attachment.type == "queued_command"`. Fica de fora todo o resto: `system`, `queue-operation`, `last-prompt`, `attachment` de hook e qualquer outro tipo. Sem registro de conversa depois do texto, o texto não fecha. A correção foi conferida numa cópia temporária do hook, na linha :92, filtrando os índices de conversa e aplicando `fecha_fala(registros[i], registros[j])` aos pares consecutivos: os 50 testes de `tests.test_hook_recibo` continuam OK, e S1, S2 e S3 dão o esperado. Os três casos entram como teste (S1 e S3 voltam, S2 cala), com um mutante que troca o filtro por "todo registro".

Esforço: P. Dono: o dono do Forge, pelo trecho em `hooks/recibo.py` (arquivo travado, que fica com o dono pela ordem de 05/12 10h27). Os testes e o mutante são do `qa-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes afetados e as três sondas acima, todos locais. Nenhuma varredura externa. A ordem de gravação dos registros assíncronos em relação ao Stop não pôde ser medida aqui: é lacuna registrada, e S1 só depende dela para acontecer no uso real, não para provar a lógica.
