---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor
commit: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, leitor das provas arquivadas (E900.1145, PR 2013)

## Achados
- A1 (recomendado) bin/forge-check:12976 · o corpo do PR diz que nada afrouxa; reproduzido: até o corte 2, parte e referência escritas à mão passam pela guarda e contam como entrega conferida. Corrigir o corpo e o título antes de pedir o rótulo: afrouxamento real, provisório.
- A2 (recomendado) bin/forge-check:13296 · reproduzido: com parte arquivada, o aviso de decisão cita a linha do texto já expandido (67), que não existe no pedido (16 linhas). Só o número erra, o veredito não. Acertar antes do uso do corte 3.

## Sondas

## Parecer
**Aprovado para a `develop`**, com a condição que o próprio PR declara: este corte e o corte 2 (E900.920) só entram juntos numa versão.

afrouxamento real: sim, provisório, até o corte 2 entrar. O leitor passa a aceitar prova vinda da parte, e a guarda que recusa a prova escrita à mão no pedido ainda não conhece a parte nem a linha de referência. A recusa nova, da parte que não confere, só aperta; ela não compensa essa falta.

- ci: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb verde

### Por que o afrouxamento não bloqueia
O desenho separa leitor e proteção em dois cortes, e o PR diz que a versão não sai só com este. Nenhuma ferramenta escreve a referência ainda. O que está errado é a frase do PR, e o rótulo depende dela.

### O que o pedido de review perguntou
| Pergunta | Resposta |
|---|---|
| A exceção de 154 linhas se justifica? | Sim. São 100 do módulo e 54 do `bin/forge-check` (37 somadas, 17 tiradas), o número declarado. O módulo sem quem o chame seria código sem uso, e converter só alguns leitores deixaria respostas diferentes para o mesmo pedido. |
| O módulo repete leitura que já existe? | Não a ponto de juntar. O `_ler_regular` (`bin/forge-check:6956`) é o mais próximo: devolve texto, não bytes para o sha256, usa outro teto e não recusa a pasta por link. O módulo também não pode importar o `bin/forge-check`. |
| Sem parte arquivada, resultado e custo iguais? | Sim. Medido abaixo. |

### Base contra head, num pedido de mentira de 604.271 bytes sem referência
Saída, erro e código de saída iguais nos três comandos. Tempo: mediana de 5 rodadas, em segundos; a máquina estava carregada, e a diferença é ruído.

| Comando | Base | Head |
|---|---|---|
| `proximo` | 1,201 | 1,059 |
| `criterios` | 0,888 | 0,893 |
| `brief` (conferir) | 1,374 | 1,366 |

### Provas dos achados
- **A1:** selo escrito direto no pedido, a guarda recusa (código 2); a linha de referência no pedido e a parte com prova, passam (código 0). Com as duas no lugar, o `proximo` da base mantém a etapa aberta e o do head a dá como entregue.
- **A2:** pedido de 16 linhas com a decisão na linha 16 e uma parte de 52 linhas; `brief` e `brief selar` citam a linha 67.

### Leitura do código
- **Leitores:** no `bin/forge-check`, as leituras de prova passam pelo `ler_pedido_inteiro` ou pelo leitor do selo. As que seguem no pedido só procuram decisão, erro ou etapa. O `bin/forge-abrir-pr` herda o leitor pelo do selo.
- **Fora dele:** faltam os cinco da lista do teste, que são a parte 2 (E900.929). O corte 3 só pode ser usado depois dela.
- **Parte inválida:** é `OSError`, que os leitores já tratam como pedido ilegível; o motivo sai em stderr mesmo quando o leitor só pula o pedido, e o `main` recusa o resto com 2.
- **Arquivar etapas:** a prova vem do texto expandido, e as linhas gravadas, do pedido como está em disco. A parte não volta ao pedido.
- **Specs antigas:** as duas só acompanham a linha que mudou; a guarda e os testes delas são os mesmos.

### Testes
`tests/test_provas_arquivadas.py`: 24 testes, verdes aqui. A suíte e as quatro specs de mutação do diff são as do CI. Pendentes no PR só os checks que esperam parecer ou rótulo.
