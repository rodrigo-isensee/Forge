---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-hora-da-trava
commit: b12c5699e701443fa8096672e61dd3d5001d435a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 (E900.1492, PR 2053, trava de junção com pid ou hora de zero à esquerda), 1.ª rodada

- ci: b12c5699e701443fa8096672e61dd3d5001d435a verde

afrouxamento real: não. A regra nova aceita um subconjunto da antiga: nenhuma trava antes recusada passa agora, e as que mudaram de lado param a rodada em vez de serem liberadas. Declarar FL-M1 a FL-M3 equivalentes não tira teste nem guarda.

## Gatilhos
Gatilhos: controle que analisa entrada (conferência de número antes da aritmética), trava por PR que protege a junção, specs de mutação de guarda.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Lido: o diff contra a base 301471d1, a função da trava inteira (`bin/forge-fechar:2853-2925`), a saída que a solta (`:774`) e as três conferências das specs FL (`:312`, `:473`, `:2887`). Nenhum outro programa do repositório lê essa trava.

1. **Trava mal escrita não libera junção em curso, fora o limite do item 2.** Rodei 35 formas no script do head e no da base, em repositório, pasta de trava e `gh` descartáveis.
   - Zero à esquerda na hora (`0100`, `09`, `0`, a hora viva com um zero na frente), no pid (`0100`, `0`, com hora vencida) e na marca de já mesclado (hora `0100`): o head para com 4, sem junção e com a trava intacta. A base juntou em todas, inclusive com `09`; o defeito corrigido é real e maior do que uma conta quebrada.
   - Sinal, número de 13 dígitos ou acima de 64 bits, base explícita (`10#`, `16#`, `0x`), expoente, ponto, nome de variável, hora ausente, retorno de carro, vazia, só espaço e linha vazia antes: ilegível nas duas versões.
   - Espaço a mais entre os campos, linha a mais depois da primeira e hora de 12 noves: a trava segue valendo e prende.
2. **Limite que fica, igual na base e fora do diff.** Hora cortada (os 4 primeiros dígitos) ou partida por um espaço no meio do número continua na forma de um número válido e antigo: a trava parece vencida, e a rodada junta. Não é explorável: quem grava nessa pasta já pode escrever uma hora antiga ou apagar a trava, e o script a cria inteira, por ligação ou troca atômica, sem deixar hora pela metade. Fica o registro, sem pedido de mudança neste PR.
3. **Os equivalentes não escondem guarda sem teste.** Em todos os caracteres Unicode, a faixa e a lista explícita deram 0 divergências com a ordem que o script fixa em `:161`, em três localidades; sem ela, em `en_US.UTF-8`, 2008. A equivalência depende só dessa linha, que vem antes das três conferências e tem mutante próprio com teste (EI-M2, em `tests/mutantes/v052-fechar-ensaio-igual.json`). Os testes dos três seguem declarados e rodam: se um matar o mutante, o CI recusa a declaração. A conferência da trava segue provada pelo M6 e pelos HT-M1 a HT-M4.
4. **Não há bloqueio eterno sem saída.** A trava ilegível não vence sozinha, de propósito: a mensagem traz o caminho e o comando de apagar. Em cada forma ilegível da sonda, apagar o arquivo e repetir fechou com código 0. Também vale para o `--limpar`, que agora para na marca de já mesclado com hora de zero à esquerda. O script não grava número assim: pid e segundos desde 1970 saem sem zero à esquerda, e a trava normal segue prendendo quando recente e vencendo no prazo (`test_trava_normal_segue_valendo`).

Provas: `tests.test_fechar_hora_da_trava` e `tests.test_fechar_trava_pr` rodados aqui, 22 testes, verdes. Suíte (10 partes), teto de pulados, instalação, catraca e as três pernas de mutação pelo CI do head, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, as sondas acima em pasta de rascunho, os testes que o diff toca e os checks do PR. Mutação não rodada localmente: vale a do CI no mesmo head. Nenhuma trava real foi lida nem alterada.
