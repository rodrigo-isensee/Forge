---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-do-registro-unico
commit: 5069d3c287d30dc2611613650fc8aff8bbfd5072
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 E1.3755 (PR 1710, teto de leitura do pedido no `forge-check`)

Gatilhos: controle do Forge (`bin/forge-check`, protegido da catraca), afrouxamento de limite (R-CONFORMIDADE).

## Para a decisão do dono
**Afrouxamento real: sim**, pequeno e com prazo.

- **O que afrouxa:** o `forge-check` passa a ler arquivo de pedido (`docs/pedidos/<x>.md` e `docs/pedidos/arquivo/<x>.md`, sem `_` no começo do nome) de 1.048.577 até 2.000.000 bytes, que antes recusava como grande demais. Vale em dois leitores: o do registro (`bin/forge-check:9758`) e o da citação de linha (`:10891`).
- **O que não afrouxa:** desenho, fala, modelo e retomada seguem em 1 MiB; nenhuma conferência deixa de ser feita.
- **Até quando:** 10/01/2027, inclusive, em UTC.
- **O que volta sozinho:** em 11/01/2027 os dois leitores voltam a 1.048.576 bytes, sem ação de ninguém. Pedido ainda maior que isso volta a ser recusado; o do v049 tem hoje 1.171.365 bytes, e arquivá-lo até lá é o cartão ARQUIVAR-REGISTRO-PEDIDO-GRANDE.
- **Base conferida:** a DECISÃO DO DONO de 2026-12-21 08:36 está no pedido release-0.50.4, linha 52: "subir o limite de leitura dos registros de pedido de 1 MB para 2 MB, com vencimento em 20 dias (10/01/2027)". O texto fala dos registros de pedido, sem nomear a ferramenta. A etapa da época (E3.4) só a aplicou no `bin/forge_erros.py`; este PR a estende ao `forge-check` com o mesmo número e a mesma data. O rótulo do dono confirma essa extensão.

## O teto maior trava a leitura ou esconde texto?
Não, nas duas.

- **Travar:** a leitura do registro continua limitada (`:9770`, teto mais 1 byte). Medi 8 formas de arquivo hostil em 1 MiB e em 2 MB: o tempo cresce na proporção do tamanho em todas. A pior, só linhas vazias, foi de 2,2 s para 3,9 s; as outras ficaram abaixo de 0,7 s. Arquivo especial no lugar do pedido é recusado sem travar.
- **Esconder:** o arquivo é lido inteiro ou recusado, nunca cortado (`:9771`). Uma decisão gravada depois de 1 MiB passa a ser cobrada (sonda). No pedido de origem de um `-REV` ou `-PR`, onde o tamanho só gerava aviso (`:10567`), o PR aperta: as decisões agora são lidas.
- **Ampliar por outro nome:** o teto sai do caminho resolvido (`:9767`); link com nome de pedido para uma fala segue em 1 MiB.

## A data vence mesmo?
Sim. Data fixa no código (`bin/forge_erros.py:25`), relógio em UTC (`:69`). Os testes novos provam 10/01 e 11/01 nos dois leitores, e que nem fuso nem variável de ambiente adiam. A sonda em 2030 também deu 1 MiB. Sem o módulo do teto ao lado, o `forge-check` sai com erro, não com teto livre (`:13881-13883`).

## Linha em `bin/forge-testes`
Não enfraquece controle: as duas edições (`:186` e `:234`) só acrescentam o teste novo ao mapa, nenhum teste sai, e a lista tem de acompanhar quem importa o `forge-check` (`:172-173`). O escopo é do review.

Os dois casos alterados em `tests/test_forge.py` (`:6106` e `:6176`) passaram a 2.000.001 bytes sem perder asserção; a recusa em 1 MiB mais 1 byte, vencido o prazo, está no teste novo.

## Achados
- A1 (recomendado) bin/forge-check:9755 · não explorável: o número e a data deste leitor passam a vir do `bin/forge_erros.py`; mudá-los segue pedindo os três pareceres e quebra testes com data literal. Cartão: avaliar para o dono do teto a mesma proteção que o leitor tem na catraca.

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 33 testes dos três módulos afetados, OK, e a sonda de tempo, arquivo especial, link e datas. No CI do head: suíte 10/10, instalação e mutação das duas specs verdes; `catraca` espera o rótulo do dono e `bateria`, os pareceres. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: 5069d3c287d30dc2611613650fc8aff8bbfd5072 verde
