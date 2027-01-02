---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicacao-com-status
commit: d00f1669eba1d3da56b498d5e4219aae7b70501a
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, um mutante por condição da recusa (E900.2095, PR 2131, volta 2)

**Veredito:** aprovado. O A3, único bloqueante da volta 1, está fechado, e o delta não muda código.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, arquivos protegidos).

afrouxamento real: não. O delta só acrescenta uma spec com três mutantes; nenhum código, guarda nem teste mudou. O rótulo é pedido porque o PR toca arquivo protegido.

## Delta lido
`84218c607cbffdd2ea35e69df8da9c39311ce63f..d00f1669eba1d3da56b498d5e4219aae7b70501a`, inteiro: um arquivo novo, `tests/mutantes/v052-publicacao-com-status-2.json`, 36 linhas.

## Detalhe dos achados
- **A3 da volta 1, fechado:** PS17 e PS18 trocam, um de cada vez, os dois operandos do `or` em `bin/forge-check:4036`; PS19 troca a condição de `bin/forge_pareceres.py:397`. Os três morreram no CI, sem erro do teste. A conferência de cobertura contra o Base-sha não traz mais nenhum `sem mutante`, e a da catraca não traz mais R-QA: restam só as duas linhas de arquivo protegido, que esperam o rótulo do dono.
- **A1 da rodada 1:** sem mudança; aberto, não explorável, nas ideias.
- **A2 da rodada 1:** segue fechado.

## CI e testes
No head revisado, concluídos e verdes: as 10 partes da suíte, a instalação, as verificações longas, as três specs de mutação (run 53333723891) e a conferência da catraca (run 53333723889). Pelo registro, PS1 a PS19 e EV9 a EV16 morreram. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui nenhum teste rodou: o delta não tem código.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do delta, registro do CI e a conferência da cobertura declarada; nenhuma suíte completa nem mutação nesta máquina.

## Volta 1 (commit 84218c607cbffdd2ea35e69df8da9c39311ce63f, reprovado)
Texto da volta 1, sem mudança além do nível dos títulos.

**Veredito:** reprovado por um bloqueante (A3), de prova e não de comportamento. O A2 da rodada 1 está fechado, e nenhum caso recusado antes passou a ser aceito.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, arquivos protegidos).

afrouxamento real: não. O delta só troca a mensagem da recusa e fecha duas quedas; o valor novo da recusa (`bin/forge-check:4004`) também é falso, e a única saída verdadeira segue sendo a confirmação. Nenhuma guarda nem asserção de teste saiu.

### Achados
- A3 (bloqueante) bin/forge-check:4036 · R-QA: condição nova de controle sem mutante declarado, nos dois operandos do `or`; o mesmo em bin/forge_pareceres.py:397 (`forma.search(motivo)`). A catraca do CI reprova por isso, não só pelo rótulo. Declarar um mutante por condição, com o teste que o mata.

### Sondas
- S1 · bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145 · espera: toda condição mudada coberta · obtido: `sem mutante` em bin/forge-check:4036 (dois operandos) e em bin/forge_pareceres.py:397

### Delta lido
`347caa3a32addba121e966b546f306e88a61db8b..84218c607cbffdd2ea35e69df8da9c39311ce63f`, cinco arquivos, inteiro.

- **Comparação dos dois heads:** os mesmos 50 casos locais, com `gh` de mentira, contra a função da volta de cada head. Passou a aceitar: nenhum. Deixou de aceitar: nenhum. Os legítimos seguem aceitos (publicado de verdade, conta dona com outra caixa, segunda página).
- **Valor novo da recusa:** quem chama só o lê como falso ou o compara para calar a `causa:` do brief selado (`bin/forge-check:4892`). Essa linha só explica, nunca decide, e calá-la não muda o código de saída.
- **Texto do `gh` na mensagem:** escolhe só a causa e a correção impressas; quebra de linha e controle de terminal seguem virando espaço.

### Detalhe dos achados
- **A3:** na rodada 1 a conferência da catraca passou, só com avisos; neste head ela falha com duas linhas R-QA (run 53327977564). O rótulo sozinho não resolve: a catraca pede também que o título declare a R-QA, o que dispensaria a prova. Caminho: uma mudança futura nesse ramo, que trata o registro ilegível, passaria sem mutante que a acuse. Não há aceitação indevida hoje. Severidade baixa, esforço P, dono: o autor da mudança. Correção mínima: mutantes em `tests/mutantes/v052-publicacao-com-status.json` para os dois operandos da linha 4036 e para a condição da linha 397, até o `--cobertura` sair sem `sem mutante`.
- **A2 da rodada 1, fechado:** `bin/forge_pareceres.py:388` captura as duas exceções. Número com 4301 e 5000 dígitos, zeros à esquerda e quatro formas de aninhamento caíam com erro cru no head anterior; agora recusam com a mensagem. Teste `test_numero_ou_aninhamento_sem_fim_recusa_com_a_mensagem`; PS10 e PS11 morreram no CI.
- **A1 da rodada 1:** aberto, não explorável; foi para as ideias, porque pede código novo.

### CI e testes
No head revisado, concluídos e verdes: as 10 partes da suíte, a instalação, as verificações longas e as duas specs de mutação (run 53327913992). Pelo registro, PS1 a PS16 e EV9 a EV16 morreram. Vermelhos: `catraca (conferência)` e `catraca` (A3). Pendente: `bateria (espera parecer)`. Aqui rodaram só sete testes do delta, verdes.

### Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código, sondas locais e a conferência da cobertura declarada; nenhuma suíte completa nem mutação nesta máquina.

## Rodada 1 (commit 347caa3a32addba121e966b546f306e88a61db8b, aprovado)
Texto publicado no PR 2131, sem mudança além do nível dos títulos.

**Veredito:** aprovado, com duas recomendações não exploráveis.

Gatilhos: controles do Forge (`bin/forge-check`, arquivo protegido).

afrouxamento real: não. A confirmação entra com `and`, depois de todas as conferências que já existiam (`bin/forge-check:4040`): só recusa a mais. Nenhuma guarda nem asserção de teste saiu; o mutante antigo que trocou de teste segue morto no CI.

### Achados
- A1 (recomendado) bin/forge_pareceres.py:373 · não explorável: a confirmação não compara o estado do status com o veredito nem o repositório do link com o do `origin`, como o `conferido` faz. Só a conta dona grava esse status. Reusar a mesma conferência.
- A2 (recomendado) bin/forge_pareceres.py:374 · não explorável: número de comentário com milhares de dígitos ou resposta aninhada demais escapa do `except`; a entrega sai 1, mas com erro cru no lugar da mensagem. Incluir ValueError e RecursionError.

### Sondas

### Ataques à confirmação
Repositório de brinquedo e `gh` de mentira. Nenhum dos casos abaixo valeu como publicado; os três controles legítimos valeram (publicado de verdade, conta dona com outra caixa, status na segunda página).
- **Outra conta** (M1.2, M1.4): sete logins parecidos ou de robô e cinco formas de `creator` sem login de texto.
- **Mais antigo:** aprovado seguido de reprovado, na mesma página e na seguinte; mais novo da dona sem descrição ou pendente.
- **Outro commit ou contexto:** status só no commit anterior; seis contextos, entre eles caixa trocada e espaço ou quebra de linha no fim.
- **Registro local editado** (M4.1): linha sem status; linha de um texto com o status de outro; comentário diferente ou de outro tipo; registro ilegível ou por link.
- **Resposta cortada ou fora do contrato** (M19.1): dezessete formas, entre elas cortada, vazia, página de erro, duas coladas e fora de UTF-8; e a resposta inteira com o `gh` saindo 1. Duas das dezessete são o A2: recusam pela queda.
- **Texto do `gh` que imita linha:** quebra de linha, retorno de carro, escape de terminal, separador de linha e inversão de direção viraram espaço; a saída da entrega não ganhou linha falsa e saiu 1.

### CI e testes
No head revisado, as 10 partes da suíte, a instalação, as verificações longas e as duas specs de mutação terminaram verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Pelo registro do CI, PS1 a PS9 morreram. Aqui rodaram só as duas classes de teste tocadas: 50 testes, verdes.

### Detalhe dos achados
- **A1:** severidade informativa, esforço P, dono: o autor da mudança. Quem grava status pela conta dona já pode gravar o certo; não há ganho.
- **A2:** severidade informativa, esforço P, dono: o autor da mudança. Falha fechada, sem aprovação indevida; só a mensagem se perde.

### Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; nenhuma suíte completa nem mutação nesta máquina.
