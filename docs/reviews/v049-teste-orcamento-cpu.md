---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-orcamento-cpu
commit: ee2a83f460afdb4b202655e00f69524c4c37c209
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, teto absoluto somado ao crescimento (E1.4201, PR 1844)

Revalidação. Delta lido com `forge-check parecer delta`: de 925188b96330252612c73387776e4df95ef1e92b a ee2a83f460afdb4b202655e00f69524c4c37c209, só `tests/test_hooks_volta_propriedades.py` e o fragmento do changelog. Revisor sem autoria no código.

## Sondas

## Parecer
Aprovado, sem achado novo. Os dois achados do parecer anterior estão resolvidos.

1. **A1, resolvido.** `TETO_DE_CPU_S` é o prazo de 10 s do Claude Code menos 2, e `acima_do_orcamento` confere os dois limites sobre a menor CPU de cada lado. O teste novo põe 9 s de CPU no `conformidade` real, fixos e proporcionais às palavras, e exige que a reprovação seja só pelo teto; sem o custo, a chamada cabe, também depois de uma tomada com pico.
2. **A2, resolvido.** A docstring diz que o custo fixo e o linear abaixo do teto não são pegos, que o corpus conta só parte deles, e que o trabalho dentro de uma chamada nativa fica fora dos dois testes.

**Sonda da função de julgamento**, com medidas falsas no lugar da CPU do hook (maior e metade, em segundos):

| Medidas | Resultado |
|---|---|
| 5 e 5; 7,9 e 4; 4,38 e 2,3 (a queda do CI; a metade é suposta) | cabe na primeira tomada |
| 8 e 8; 8 e 4, nas três tomadas | reprova pelo teto |
| 2,7 e 0,9, nas três tomadas | reprova pelo crescimento |
| 9 e 2,2, nas três tomadas | reprova pelos dois |
| pico de 9 em uma ou em duas tomadas, depois uma normal | cabe |

**Testes.** Os três testes de orçamento OK em 362 s, com carga entre 27 e 40 em 4 núcleos: pior CPU de 1,55 s e maior crescimento de 1,74 vez, para os limites de 8 s e 3 vezes.

**A faixa de 3 s a 8 s, contra o corte de 10 s.** A tabela do corpo está certa: o teto antigo ia de 3 s a 7,5 s conforme a carga (`prazo_da_decisao`), e o custo fixo ou linear nessa faixa agora passa.

- O teto fica abaixo do corte, então a decisão que gasta 10 s de CPU na máquina do teste reprova.
- A margem encolhe: de 3,3 vezes (3 s, máquina livre) para 1,25 vez. O corte conta relógio, e o teste conta CPU; uma decisão de 7,9 s aprovada aqui passaria de 10 s numa máquina 1,3 vez mais lenta ou carregada.
- O que segura esse caso em produção é o vigia, que recusa entre 3 s e 7,5 s e que o diff não toca. Ficam de fora a plataforma sem `SIGALRM` e o passo nativo que o alarme não interrompe, e os dois exigem antes uma mudança futura nos hooks: o pior caso de hoje é de 1,55 s aqui e 4,38 s no CI.
- A troca é aceitável: um teto mais baixo voltaria a reprovar PR que não toca os hooks, que é o defeito a corrigir. Um executor 1,8 vez mais lento que o pior já visto ainda derrubaria o teste, como o corpo declara.

afrouxamento real: sim. O teste, que é controle da fábrica, deixa de reprovar o custo fixo e o linear entre 3 s e 8 s, e o quadrático pequeno que o custo fixo do `parecer` esconde em mil palavras; nenhum outro teste cobre toda essa faixa. Nenhum controle em produção fica mais fraco. A perda é menor que a da versão anterior, que deixava passar também de 8 s em diante. O PR pede o rótulo (`R-DECISAO`).

CI lido com `gh pr checks 1844` no `commit:`: verde, com as dez partes da suíte e a mutação; pendente só `bateria (espera parecer)`.

- ci: ee2a83f460afdb4b202655e00f69524c4c37c209 verde
