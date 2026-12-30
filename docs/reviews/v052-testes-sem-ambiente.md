---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-sem-ambiente
commit: 41b1814ce68a8007781267b0d3d49d6e64ddc177
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052 E900.1155, testes que não dependem da carga nem do ambiente (PR 2016)

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:45 · módulo que na carga espera um filho travado: o processo sai no prazo, mas o filho segura a saída e o teste só cai na soma dos prazos (reproduzido: prazo 3 s, caiu em 15 s; com 585 módulos de 120 s, 19,5 h) e sem a pilha. Matar o grupo do filho no prazo resolve

## Parecer
Aprovado. Nenhum teste passou a provar menos: nenhum caso ou asserção saiu, e cada conserto, desfeito, derruba o teste novo dele.

**Carga dirigida (`tests/apoio_carga_dirigida.py`).** O prazo de 120 s passou da soma para cada módulo. Sondas com prazo de 3 s:

| Módulo | Resultado |
|---|---|
| dorme sem fim | reprova em 3,1 s, com o arquivo e a linha na pilha |
| laço em Python | reprova em 3,0 s, com o arquivo e a linha |
| deixa uma thread viva no fim | reprova em 3,1 s, sem apontar o módulo |
| espera um filho que segura a saída | reprova só na soma dos prazos, 15 s para 4 módulos (A1) |
| erro de importação | reprova na hora |
| módulo bom | passa |

O A1 não bloqueia porque o caso continua vermelho: nunca passa. O que piora é o tempo e o diagnóstico; no CI, o limite do job encerra antes.

**HOME da fixture (`tests/test_hooks.py`).** O risco era a fixture ficar verde por outro motivo com o HOME novo. Das 3767 fixtures, 2703 não declaram HOME, e 65 delas têm texto que pode depender dele. Rodei as 65 com o HOME herdado e com o novo: código, stdout e stderr iguais em todas, e todas passam. As outras valem pelo CI. Sem o HOME próprio, as 4 fixtures do teste novo caem.

**Teste do soltar (`tests/test_jarvis_soltar.py`).** Sem o `gh` falso, o teste novo acusa a chamada do `gh` de quem roda; sem o filtro das variáveis, ele também cai. Os casos que precisam de outro `gh` gravam o próprio por cima e continuam iguais.

afrouxamento real: não. Sai o teto de 120 s para a soma das cargas, que media a máquina e o número de módulos e era o defeito do cartão; o controle, reprovar o módulo que trava, continua, e agora diz onde parou. O PR está com o rótulo `afrouxa-regra`, embora o texto dele diga "sem afrouxamento real"; por este review o rótulo não é necessário, e a decisão sobre ele não é do review.

- ci: 41b1814ce68a8007781267b0d3d49d6e64ddc177 verde

Checks lidos nesse head: suíte nas 10 partes, mutação da spec do item, instalação, verificações longas e catraca passaram; só faltava o parecer. À mão: `tests.test_ambiente_git`, 39 testes, e `tests.test_jarvis_soltar`, 27 testes, os dois verdes com a máquina carregada.

Regras de leitura que alcançam o diff (nomes, duplicação, regras com ID): sem achado. O item é só de teste e fica dentro do teto por item.

Não testado: a suíte inteira e a mutação à mão (valem as do CI), e a comparação dos dois HOMEs nas fixtures sem texto que dependa dele.
