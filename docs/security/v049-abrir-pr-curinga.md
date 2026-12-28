---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 01400bf897864a2c266d918213de1c4ae4bd0598
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (E1.4345, PR 1904), volta por delta

Gatilhos: controles do Forge (hooks/conformidade.py, política `pr_criar`).

- ci: 01400bf897864a2c266d918213de1c4ae4bd0598 verde

afrouxamento real: não. Nenhuma regra, política, lista ou mensagem mudou desde o parecer anterior. A função que casa o curinga foi reescrita e responde o mesmo que a da develop para todos os nomes que o hook compara. As duas condições por caractere que a catraca aponta saíram porque a biblioteca padrão faz o mesmo trabalho; os testes e os mutantes delas continuam, no texto novo.

## Delta lido
`forge-check parecer delta`, de 3a7baabc a 01400bf8, sem o que veio da develop: `curinga_preparado` e `glob_casa` (`hooks/conformidade.py:749-759`), o `import` e três testes. Lidos também as specs de mutantes, o fragmento, os commits e o corpo do PR. Contra a develop (e1f7809d), o hook só difere no que o PR declara: a junção não trouxe outra mudança.

## Achados anteriores
- **A1 (custo do casamento): fechado, com o corte 1 inteiro.**
  - Colchete que não fecha: a troca vai só até o último fecho, e o resto é literal (`hooks/conformidade.py:753-754`). Nas medidas de 5 mil e 20 mil caracteres, a CPU cresceu perto de 4 vezes, com máximo de 0,063 s.
  - Preparo único: o padrão é preparado uma vez por palavra (`hooks/conformidade.py:749`) e serve à lista inteira de nomes.
  - Teste na sessão do Forge: `test_o_curinga_longo_nao_muda_a_decisao_da_linha` roda nos dois modos com o prazo de produção e exige a recusa pela regra da própria linha, que é outro texto e outra regra que a recusa por prazo.
- **A2 (lista do shell): fechado.** O corpo do PR declara a leitura que passa a ser recusada e o contorno.

## O que foi conferido
- **Entrada que mude a decisão em relação à develop: nenhuma achada.** Comparei as duas funções em todos os padrões de até 5 caracteres de um alfabeto de 7 (curingas, colchetes, negação e letra), contra 14 nomes: 274.512 pares. Mais 40.000 pares sorteados a partir dos nomes reais do hook, com maiúsculas especiais, barra e quebra de linha no padrão: 0 diferenças.
- A única diferença entre as funções (365 pares) pede quebra de linha dentro do nome comparado. Os nomes são constantes do hook e nenhum tem quebra de linha, então ela não chega a uma decisão.
- **Linha inteira:** 30 linhas (5 palavras longas, 3 usos, 2 modos), cada uma seguida da chamada da ferramenta por quem não tem o papel. As 30 foram recusadas por decisão, nenhuma por prazo: 25 pela política `pr_criar` e 5, no projeto, pela regra do destino calculado, que fala antes.
- `tests/test_conformidade_abrir_pr_papel.py` no head: 9 testes, verdes. A suíte inteira e a mutação são as do CI.
- **Texto público:** commits, corpo, fragmento e testes não ensinam desvio.
- As sondas só leem a decisão do hook; nenhum comando delas foi executado.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste do PR e sondas locais. Não verificado: o texto dos logs do CI (só o estado dos checks). Varredura de segredos e de dependências não rodou aqui; o diff não toca credencial nem dependência.
