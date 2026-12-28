---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rodada-superada
commit: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, a rodada superada da catraca não deixa o PR vermelho (PR 1845, E1.4161)

## Parecer
Aprovado, sem achados. A rodada velha deixa de pintar o PR de vermelho e a barreira continua igual. Quem revisou não escreveu o código.

- ci: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e verde

**afrouxamento real: não.** O check exigido na `develop` é o nome exato `catraca`, e a rodada superada nunca o emite em verde: ou sai com outro nome, e o exigido segue ausente ou no vermelho anterior, ou sai vermelha. O que muda é o sinal, de vermelho para ausente. O rótulo é pedido só porque o diff toca um workflow protegido.

**Cada ramo do passo "Rodada mais nova no mesmo head decide".**

| Situação | Antes | Agora | O PR pode mesclar por causa dela? |
|---|---|---|---|
| Sem rodada mais nova (a que vale) | `catraca`, ou o nome da espera do rótulo | igual; nem lê o último check | só se ela mesma aprova, como antes |
| Superada, sem `catraca` no head | `catraca` vermelho | `catraca (rodada superada)` verde | não, o exigido falta |
| Superada, último `catraca` vermelho, cancelado, com prazo estourado, vencido ou pedindo ação | `catraca` vermelho | `catraca (rodada superada)` verde | não, o vermelho anterior continua |
| Superada, último `catraca` verde, pulado, neutro ou em andamento | `catraca` vermelho | igual | não, o vermelho cobre o verde velho |
| A consulta das rodadas ou a do último check falha | `catraca` vermelho | igual | não |
| Regras ou texto do PR reprovam | `catraca` vermelho | igual; o passo nem roda | não |

O nome próprio só vale com a conferência em sucesso, condição que o agregador já tinha. O filtro que lê o último `catraca` é idêntico ao da espera do rótulo.

**O nome novo confunde quem lê os checks? Não.**

| Leitor | Com `catraca (rodada superada)` no head |
|---|---|
| Vigia do CI | sozinha, continua esperando o `catraca`; com a espera do rótulo, sai como espera; com `catraca` verde ou vermelho, vale o `catraca` |
| `forge-fechar` | não a toma por `catraca` nem por espera do rótulo; o exigido ausente faz esperar, sem mesclar |
| `forge-check` | confere o exigido pelo nome exato; ausente reprova |
| `espera.yml` | compara o nome inteiro; não grava nem encerra o sinal amarelo |
| `tests/catraca.py` | das rodadas do head usa a data de criação, não a conclusão |

O vigia e as duas funções do `forge-fechar` que reconhecem a espera do rótulo foram executados com esses nomes; os outros três foram lidos.

**Testes.** `tests/test_catraca_rodada_superada.py` e `tests/test_espera_amarela.py`: 24 testes, todos verdes na minha cópia. O teste novo executa o próprio texto do passo, com um `gh` falso, e cobre os ramos da tabela, menos dois: a falha da consulta das rodadas, cuja linha não mudou, e a reprovação das regras ou do texto. O filtro, que o `gh` falso não exercita, rodei à parte com respostas montadas: vazio, verde seguido de vermelho, vermelho seguido de verde, verde de outro aplicativo e em andamento deram o esperado. A suíte e a mutação são as do CI deste commit, em que o job da mutação da spec do diff passou.

**Não verificado.** O ramo da rodada superada ainda não aconteceu no GitHub: este head teve uma só rodada da catraca, a que vale, e ela passou pelo passo novo. O registro da mutação não foi aberto, porque o sandbox não libera o destino dele; vale a conclusão do job. A contagem de 93 rodadas é a do levantamento da E1.4143 e não foi refeita.
