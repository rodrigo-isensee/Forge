---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: 02787726613a139731bf0c36b758b6bd0447f292
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1184 (PR 2011, volta 1)

Aprovado, sem achado novo. Os dois recomendados da rodada anterior fecharam. Restam duas formas em que a branch aceita o que a develop recusa. Nenhuma das duas esconde um afrouxamento de quem lê o PR, e o passo de regras continua a exigir o rótulo do dono.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: 02787726613a139731bf0c36b758b6bd0447f292 verde

## Delta lido
De `d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209` a `02787726613a139731bf0c36b758b6bd0447f292`. Em `tests/catraca.py` muda só `violacoes_do_rotulo_declarado`. O resto é teste, specs de mutação e o fragmento do changelog. O leitor da página (`corpo_na_tela`), a lista da main, as seções e o teto não mudaram desde a rodada anterior.

## Detalhe dos achados
- **A1 fechado.** A linha do rótulo agora é procurada em duas leituras, a da develop e a da página, e barra se aparecer em qualquer uma (`tests/catraca.py:2514-2522`). As formas de etiqueta e de cerca recuada têm caso de teste em `test_o_que_a_leitura_de_antes_barra_segue_barrado`.
- **A2 fechado.** O texto da imagem não vale mais como qualificador do modelo quando a leitura da develop vê a linha sem ele. O caso está no mesmo teste.
- **Por que nada se perde na linha do rótulo.** A primeira leitura tira os mesmos comentários fechados e os mesmos caracteres invisíveis que a develop. A expressão nova aceita antes e dentro da linha tudo o que a antiga aceitava, e a exceção do modelo é a mesma. Conclusão por leitura do código, apoiada nos casos de teste.

## As duas formas que restam
| Forma | Esconde um afrouxamento de quem lê o PR? | Outro passo ainda exige o rótulo? |
|---|---|---|
| 1. Item da lista da main ou seção depois de um sinal de comentário que é só texto (em código, escapado ou em atributo de uma linha) | Não. O que passa a contar está à vista na página. | Sim, para arquivo protegido. |
| 2. Item, seção ou linha do teto depois de uma quebra de linha feita só com CR | Não. O CR é trocado pela quebra comum antes da leitura (`tests/catraca.py:2073`), e o corpo recebe a mesma resposta que teria com ela. | Sim, para arquivo protegido. |

O passo de regras decide pelos arquivos do diff (`regra_protegidos`, `tests/catraca.py:1331`), que esta branch não muda, e não lê o corpo do PR para dispensar o rótulo. A presença do item na lista da main só é conferida no passo da lista: ali não há segundo controle, e o item visível cumpre o que ela pede. A exigência de seção e a de teto também são só do passo do texto, e nenhuma delas dispensa o rótulo.

## Há afrouxamento real de controle?
**afrouxamento real: sim**, pequeno: nas duas formas da tabela, a develop recusa e a branch aceita. O que sai é recusa de texto que a página mostra. A linha do rótulo não afrouxa mais, e a exigência do rótulo do dono não muda.

## Provas
- `tests/test_catraca_corpo_do_pr.py` na cópia de revisão: 12 testes, `OK`.
- Passo de regras do código revisado, no diff real desta branch e sem o rótulo: recusa `tests/catraca.py` e pede o rótulo do dono (código 1 fora do CI). No CI do commit revisado, a conferência está verde e o check exigido `catraca` espera o rótulo.
- CI do commit revisado: suíte, instalação e mutação verdes, inclusive a spec nova `tests/mutantes/v052-catraca-le-a-lista-5.json`. Pendentes só os checks que esperam o parecer e o rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste do diff e passo de regras. Não verificado: a comparação própria com corpos aleatórios entre a develop e a branch não rodou, porque um controle local recusou o comando. Os números dessa comparação na descrição do PR são do autor e não foram reproduzidos aqui. Também não houve comparação com a página gerada pelo GitHub. Suíte e mutação só no CI.
