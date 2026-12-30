---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-semaforo-testes
commit: a5e9ba77bcf91ac51f2a6747b7a505423258b972
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, E900.879 (PR 1977, testes do semáforo)

- ci: a5e9ba77bcf91ac51f2a6747b7a505423258b972 verde

Aprovado: os dois testes provam mais do que antes. A suíte e a mutação são as do CI do head.

afrouxamento real: não. Nenhuma asserção saiu sem substituta igual ou mais forte, e o código de produção não muda. Um caso de duas mudanças juntas (bin/forge-mutante sem a linha do interpretador e com uma segunda definição) a base acusa e o head não; hoje o arquivo é lido, e o caso está em A2.

## Achados

- A1 (recomendado) tests/test_esperar_a_vez_unica.py:154 · atribuição em tupla passa: plantadas em hooks/pesado.py as formas `pedir, outro = semaforo.esperar_a_vez, 1` e `esperar_a_vez, outro = None, 1`, o teste fica verde. A base também não as acusava.
- A2 (recomendado) tests/test_esperar_a_vez_unica.py:96 · o conjunto mínimo lido não exige bin/forge-mutante: sem a linha do interpretador e com uma segunda definição, o arquivo sai da varredura e o teste passa; a base reprovava.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Segunda definição, apelido e atribuição reprovam | test_uma_so_definicao_da_espera_nos_bin, com sondas 1 a 3 | bin/ sem extensão e hooks/ | passou (formas em tupla: A1) |
| No código de hoje passa | os dois módulos no head | n/a | passou |
| Pasta da vez trocada reprova | os dois testes `pede_a_vez`, com sondas 4 e 5 | plugin separado do projeto | passou |
| Nenhuma asserção mais fraca | diff lido e sondas 6 e 7 no head e na base | link simbólico e envio | passou (ressalva em A2) |

## Cenários e resultado real

No head, `python3 -B -m unittest tests.test_esperar_a_vez_unica tests.test_semaforo_rodada`, em cópia descartável: `Ran 20 tests in 15.476s`, `OK`. A varredura lê 78 arquivos, inclui bin/forge-mutante e acha só a definição do módulo.

Sondas em cópias descartáveis, fora da cópia do autor. "Reprova" é o teste do critério ficando vermelho.

| Sonda | Mudança plantada | Base 0f2beb153 | Head a5e9ba77b |
|---|---|---|---|
| 1 | segunda definição em bin/forge-testes | reprova | reprova |
| 2 | import com apelido em hooks/pesado.py | passa | reprova |
| 3 | atribuição em bin/forge-mutante | passa | reprova |
| 4 | forge-mutante pede a vez na pasta do plugin | passa | reprova |
| 5 | forge-testes pede a vez na pasta do projeto | passa | reprova |
| 6 | sem a guarda de link simbólico | reprova (2 testes) | reprova (2 testes) |
| 7 | sem a guarda do envio | reprova | reprova |
| 8 | hook lido da pasta da rodada | passa o teste do forge-mutante | reprova |
| 9 | atribuição em tupla (duas formas) | passa | passa (A1) |
| 10 | forge-mutante sem a linha do interpretador, com segunda definição | reprova | passa (A2) |

Vermelho antes do verde: o diff é só de testes e changelog, sem implementação a retirar; a falha observada é a das sondas 2 a 5 e 8, que só o head acusa. Mutantes declarados: nenhuma linha de guarda de produção mudou.

CI do head (`gh pr checks 1977`): suíte nas 10 partes, teto de pulados, instalação, mutação das specs do diff e catraca verdes; `bateria` em espera do parecer.
