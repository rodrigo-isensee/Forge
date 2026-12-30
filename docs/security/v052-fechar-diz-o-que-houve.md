---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-diz-o-que-houve
commit: 705a5c7d6698aa7985e253419c99eba9e5391511
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, o fechamento diz o que houve e confere de novo se a base anda na junção (E900.1048, PR 1996)

Revalidação por delta: `1ec2586877c2d357c2cee03521a7b7f3c6124c59..705a5c7d6698aa7985e253419c99eba9e5391511`, em `bin/forge-fechar` e no teste dele.

## Gatilhos
Gatilhos: controles do Forge (o fechamento que junta na develop)

## Achados

## Detalhe dos achados
**A1 fechado.** O recomeço leva o número do PR (`bin/forge-fechar:1829`), e a repetição só segue com esse PR aberto, ou já juntado com o head e a base conferidos (`bin/forge-fechar:3247`). Fechado, trocado ou ausente da lista: para, sem PR novo e sem segunda junção. O recomeço do 2b repassa o número. As sondas da rodada anterior que reproduziam o defeito agora param; no teste, a classe `PrDaPrimeiraRodada`.

**A2 fechado.** As esperas do passo 6 releem o PR (`bin/forge-fechar:1775` e `bin/forge-fechar:1801`): juntado por outra sessão, segue para a conferência final de head, base e commit de merge; fechado, para na hora. A mesma sonda agora termina sem esperar o prazo e sem a frase falsa. No teste, a classe `OutraSessaoNoPasso6`.

## Limites declarados pelo autor
| Limite | Gravidade | Motivo |
|---|---|---|
| PR fechado entre a leitura da lista e o envio do 2b, na repetição | informativa | Reproduzido: sobe só o merge limpo da base, na própria branch; a rodada seguinte para, sem PR novo nem junção. |
| Head já na base e estado do PR ilegível, na repetição | informativa | Reproduzido: segue para a limpeza sem juntar. O conteúdo já está na base, então a limpeza não perde commit. |

Nenhum dos dois pede correção neste PR.

## Opção interna `--repetida <n>`
Quem a passa à mão não ganha nada. Ela não pula parecer, check, rótulo nem conferência da junção; só acrescenta a conferência do número e gasta o teto de repetições. Número de outro PR para; sem número, ou com valor que não é número, para antes de qualquer leitura. A herança da trava segue pedindo o pid da dona e a marca do processo pai, como antes.

## O que mais foi lido no delta
- **Frase da parada:** a releitura do estado só muda o texto; o código de saída continua o da parada, e a leitura que falha é dita. Nenhum outro script decide pela frase.
- **PR juntado por outra sessão:** só pula o que é de antes da junção; o sucesso ainda exige o mesmo PR, o head conferido, a base certa e o commit de merge.
- **Fora do delta:** uma janela da primeira rodada, igual no código da base, vai ao relatório como cartão. Este PR não a cria nem a aumenta.

## Afrouxamento
afrouxamento real: não. Nenhuma conferência saiu; o delta acrescenta a do número do PR e a do PR fechado. As conferências puladas são as de antes de uma junção que já aconteceu.

## Provas
- `python3 -m unittest tests.test_fechar_diz_o_que_houve`: 46 testes, OK.
- As dez sondas da rodada anterior e nove novas, em repositório, casa, remoto e `gh` descartáveis.
- A suíte e a mutação são as do CI; o único check pendente é o que espera o parecer.

- ci: 705a5c7d6698aa7985e253419c99eba9e5391511 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática e sondas locais; nenhuma ferramenta faltou.
