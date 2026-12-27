---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, prova de arquivo fora da forma reprova (PR 1829, E1.4088)

Aprovado. O bloqueante da rodada anterior fechou no selo e na entrega. Contra a base da `develop`, o PR não afrouxa controle.

Gatilhos: controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`)

- ci: 89d3fa3cb8b540c479cbf0ae1359b5cec570e69e verde

Esperam, fora desse verde, só a `bateria` (os pareceres) e a `catraca` (o rótulo do dono).

## Delta lido
De `e67fa1efbeda030eaadf494a3270845b3f2639d2` ao commit revisado; no domínio, só `bin/forge-check`. Para a pergunta sobre a `develop`, também o diff inteiro do PR em `bin/`, contra `91917c8cd01416cb86b49a5623bd14e5f0d0a895`; a `develop` avançou desde então sem tocar esse arquivo.

## Achados anteriores
| Ponto | Estado |
|---|---|
| A1 da E1.4080 (bloqueante) | fechado. O selo recusa a prova de tipo conhecido fora do começo da linha e ensina a forma (`bin/forge-check:9603`); a entrega voltou a lê-la como a `develop` (`bin/forge-check:13495`) |
| Os dois recomendados da E1.4066 | seguem fechados na forma relatada (`bin/forge-check:9582`) |
| Variantes da mesma família, descritas no relatório da E1.4080 | seguem abertas, iguais à base, fora do delta: recomendação de severidade baixa, para cartão |

## O PR afrouxa algum controle?
Não, pela leitura do diff inteiro em `bin/` e pela sonda abaixo.
- **Entrega:** nenhuma linha que a base reprovava passa a cumprir. Só o tipo `arquivo` muda, e reprova mais.
- **Selo:** nenhuma linha que a base recusava passa a ser aceita; só recusa mais.

## Provas
- Sonda comparativa das duas versões (base e commit revisado): 612 linhas, de 36 inícios de linha por 17 grafias do rótulo, e mais 324 linhas com os tipos de prova. Afrouxamentos: 0 no selo e 0 na entrega. Fora da sonda: o tipo `push` e a execução dos `cmd`, conferidos só pela leitura do diff, que não os toca.
- Com a grafia normal do rótulo, toda linha que o selo ainda aceita é lida pela entrega, que reprova o arquivo ausente.
- `tests.test_prova_arquivo_forma`: 15 testes, `OK`, na cópia de revisão. Inclui, de ponta a ponta, a sonda S1 da rodada anterior no selo e o brief já selado na entrega.
- Efeito em uso: em 16194 briefs gravados, nenhuma linha cai na recusa nova do começo da linha.
- Custo: entrada de centenas de milhares de caracteres analisada em 0,01 s, sem crescimento anormal.
- Suíte e mutação das duas specs do PR: verdes no CI do commit revisado; não repetidas aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda e o teste do PR. Varredura de segredos não rodada à parte: o diff não traz configuração nem credencial.
