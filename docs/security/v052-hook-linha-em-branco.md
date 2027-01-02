---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-linha-em-branco
commit: feb91d03cfd0c83f3bc4b0f1fbca15ab46c75931
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: PR 2104, linhas em branco antes de uma decisão (v052 E900.1829)

## Resumo
A exceção nova (`so_linhas_em_branco`, `hooks/conformidade.py:2100`) só se aplica quando as linhas não vazias são as mesmas, na mesma ordem. Nenhuma edição que ela aceitou mudou o que os leitores das decisões contam.

afrouxamento real: sim. A edição que só mexe em linhas em branco antes de uma decisão era recusada e passa a ser aceita. A decisão do dono de 30/12 15:24, item 8 (LINHA-PROTEGIDA-ATRAVESSA-LINHA), a cobre, e a exceção não solta outra forma de edição.

## Gatilhos
Gatilhos: controles do Forge (`hooks/conformidade.py`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste diff. O que foi conferido:
- **Por construção:** a comparação é pela linha do LF, com o texto inteiro de cada linha não vazia. Os leitores das decisões leem linha a linha, e uma linha vazia nunca é decisão; por isso a conta, o texto e a ordem ficam iguais.
- **Edit e MultiEdit** (`hooks/conformidade.py:2123`): a exceção pede a igualdade em todas as leituras da edição, não em uma só. Entrada que o hook não lê segue recusada.
- **Write** (`hooks/conformidade.py:2127`): conteúdo que não é texto segue recusado.
- **Edições geradas:** 564.684, em pasta vazia, com nove quebras fora do comum, CRLF, espaços especiais, aspas de outra forma e até quatro edições em sequência. A exceção liberou 12.930. Em 7.323 delas comparei o texto de antes e o de depois nos leitores de decisão, de pergunta e de linha de portão: nenhuma diferença. As outras 5.607 o modelo da ferramenta de edição não aplica, e não há texto final a comparar.
- **Hook em processo próprio:** 13 casos de edição (tirar, mudar, trocar a quebra, recuo com caractere invisível, tirar o selo junto com a linha em branco). Nenhum dos que passaram tirou ou mudou o texto de uma linha protegida.
- **Volume:** com 20 mil e 60 mil linhas em branco e a decisão tirada, o hook recusou pelo prazo (falha fechada).

Observações fora deste diff seguem no relatório da etapa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e sondas locais. A suíte e a mutação são as do CI do PR 2104 neste commit, verdes; não rodei nenhuma das duas nesta máquina.
