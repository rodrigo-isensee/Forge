---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-diz-o-que-houve
commit: 1ec2586877c2d357c2cee03521a7b7f3c6124c59
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, o fechamento diz o que houve e confere de novo se a base anda na junção (E900.1021, PR 1996)

## Gatilhos
Gatilhos: controles do Forge (o fechamento que junta na develop)

## Achados
- A1 (bloqueante) bin/forge-fechar:1814 · O recomeço não leva o número do PR da primeira rodada: se outra sessão fecha o PR nesse meio, o passo 3 abre outro e o junta, sem o título nem o pedido de rótulo do primeiro. Na base, a mesma recusa parava. Reproduzido.
- A2 (recomendado) bin/forge-fechar:3446 · não explorável: PR juntado por outra sessão já dentro do passo 6 espera o estado CLEAN até o fim do prazo e sai com "nada foi mesclado". Para sem juntar, mas a frase não é verdade. Reproduzido.

## Detalhe dos achados
**A1** · severidade média · esforço P · dono: tech-lead.
- Evidência: `repetir_do_2b` (`bin/forge-fechar:1814`) recomeça só com os argumentos originais. O recomeço procura um PR aberto da branch e, sem nenhum, cria um (`bin/forge-fechar:3266`).
- Efeito: fechar o PR é um pedido de parada, e o fechamento passa por cima dele. O PR novo nasce com o título e o corpo padrão, então o passo 5 não vê o rótulo que o título do primeiro pedia. Os pareceres e os checks do head novo continuam exigidos, e a catraca segura o que ela mesma detecta.
- Comparação: a mesma sequência, em ambiente descartável, parou no passo 6 com o código da base e terminou em junção com o do head revisado.
- Correção mínima: o recomeço de `repetir_do_2b` leva o número do PR e o repassa ao recomeço do 2b que vier depois. Com esse número, o fechamento só segue se esse mesmo PR estiver aberto, ou já juntado com o head conferido. Fechado, ausente, outro número ou leitura que falha param antes de o 2b enviar a base e antes do passo 3. Teste: PR fechado no recomeço, antes do 2b e depois do envio dele, sem PR novo e sem segunda junção.

**A2** · severidade baixa · esforço P · dono: tech-lead.
- Evidência: a releitura de `bin/forge-fechar:3446` em diante não olha se o PR já consta como juntado antes de esperar o CLEAN. O GitHub devolve UNKNOWN para PR já juntado (lido num PR real).
- Efeito: espera inútil e mensagem errada; nenhuma junção indevida. O comportamento é anterior a este PR.
- Correção mínima: depois de cada releitura do passo 6, seguir para a conferência do PR juntado quando o estado for MERGED.

## O que foi percorrido
| Situação | Resultado |
|---|---|
| Base anda uma vez | cadeia inteira refeita; pareceres, 2b e checks lidos no head novo |
| Base anda de novo | para no teto, trava solta |
| Conflito, patch mudado ou rótulo já aplicado na base nova | para no 2b, sem enviar |
| Parecer que deixa de valer, no recomeço ou só no head novo | para no passo 1 |
| Head trocado por outra sessão na recusa | o recomeço confere o head da vez; recusado pelos pareceres, para |
| Check vermelho no head novo | para, sem segunda junção |
| Rótulo tirado, com o título que o pede | para no passo 5 |
| PR fechado no instante da recusa | para no passo 6 |
| PR fechado durante o recomeço | A1 |
| PR juntado por outra sessão antes do 6a, no 6b ou no recomeço | não junta de novo e diz o que houve |
| PR juntado por outra sessão dentro do passo 6 | A2 |

- **Título do PR da versão:** só declara. Os IDs saem com a mesma forma que a catraca lê, e sem o rótulo do dono ela segue segurando; o script não aplica rótulo.
- **Trava por PR:** o recomeço mais fundo passa a citar o pid da dona pelo ambiente, no lugar de ser filho direto dela. É declaração, não prova, e segue exigindo a marca do processo pai. A trava coordena sessões da mesma conta e nenhuma conferência da junção depende dela.
- **Parecer corrigido:** muda só a busca e o aviso; quem decide é o `forge-check`.

## Afrouxamento
afrouxamento real: não. Nenhuma regra protegida nem conferência da junção foi tirada: a cadeia é refeita inteira, com teto, e as duas conferências puladas são as de antes de uma junção que já aconteceu. O A1 é defeito a corrigir, não regra a liberar por rótulo.

## Provas
- `python3 -m unittest tests.test_fechar_diz_o_que_houve`: 29 testes, OK.
- Dez sondas próprias em repositório, casa, remoto e `gh` descartáveis; as duas do PR fechado rodaram também com o código da base.
- A suíte e a mutação são as do CI; o único check pendente é o que espera o parecer.

- ci: 1ec2586877c2d357c2cee03521a7b7f3c6124c59 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais; nenhuma ferramenta faltou.
