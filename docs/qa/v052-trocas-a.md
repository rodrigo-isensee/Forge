---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-a
commit: 9489fd588973a8a977bce98e3b35b9814fbeb24f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, trocas de texto dos testes (PR 1958)

As 231 trocas acusam o trecho ausente sem mudar o que os testes provam. Aprovado.

afrouxamento real: não. Tirado o `trocar`, a árvore sintática dos 9 módulos é igual à da base: a única diferença de comportamento é falhar quando o trecho é vazio ou não existe.

- ci: 9489fd588973a8a977bce98e3b35b9814fbeb24f verde
Lido por `gh pr checks 1958` com o head do PR neste sha: tudo concluído e verde fora o check que espera o parecer. A suíte completa é a do CI.

## Plano
- Equivalência: comparar cada módulo mudado com o da base, desfeitas as chamadas a `trocar` e o import.
- Contagem: funções `test_` e asserções (`assert` e chamadas `assert*`) por módulo, na base e no head.
- Sumiço: em cópia descartável, somar ao trecho procurado um marcador que não existe no texto e rodar um teste que passa pela chamada; a mensagem de `trocar` tem de aparecer.
- Controle do sumiço: o mesmo marcador com `str.replace` (a forma da base) no mesmo ponto.
- Acessibilidade e permissões: não se aplicam (só testes e changelog).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O teste acusa o trecho que sumiu | sabotagem por amostra nos 9 módulos | trecho ausente | passou: 33 de 33 pontos acusaram |
| Testes e asserções iguais aos da base | contagem pela árvore sintática | nenhum teste ou asserção a menos | passou: iguais nos 9 |
| O que os testes provam não muda | equivalência sintática com a base | argumentos e número de trocas | passou nos 9 |

## Cenários e resultado real

### Equivalência e contagem (base ec310651ee, head 9489fd5889)
| Módulo | testes | asserções | trocas |
|---|---|---|---|
| tests/test_brief_ej34_sonda.py | 12 = 12 | 22 = 22 | 13 |
| tests/test_brief_sonda_escrita.py | 24 = 24 | 56 = 56 | 14 |
| tests/test_catraca.py | 584 = 584 | 995 = 995 | 81 |
| tests/test_erros_no_brief.py | 49 = 49 | 150 = 150 | 9 |
| tests/test_etapa_do_brief.py | 89 = 89 | 228 = 228 | 39 |
| tests/test_forge_dono.py | 113 = 113 | 258 = 258 | 24 |
| tests/test_selo_e_entrega.py | 218 = 218 | 509 = 509 | 19 |
| tests/test_selo_paralelo.py | 36 = 36 | 93 = 93 | 15 |
| tests/test_volta_por_delta.py | 118 = 118 | 411 = 411 | 17 |

Total de trocas: 231. A igualdade sintática valeu nos 9.

### Sumiço do trecho (amostra, um teste por vez)
| Módulo | linhas sabotadas | com `str.replace` o teste seguia verde em |
|---|---|---|
| test_brief_ej34_sonda | 47, 95, 138 | nenhuma |
| test_brief_sonda_escrita | 63, 129, 161 | nenhuma |
| test_catraca | 511, 562, 660, 678, 746, 947, 1644, 1776 | 660, 746, 1644 |
| test_erros_no_brief | 344, 366, 428 | 366 |
| test_etapa_do_brief | 184, 530 (as duas chamadas), 988 | 530 (a interna) |
| test_forge_dono | 125, 295, 340 | nenhuma |
| test_selo_e_entrega | 111, 262, 2514 | nenhuma |
| test_selo_paralelo | 152, 193, 441 | 441 |
| test_volta_por_delta | 792, 1128, 1432 | nenhuma |

Com `trocar`, os 33 pontos falharam com "trocar: o trecho não existe". Com `str.replace`, 6 seguiam verdes (o ganho da mudança) e os outros 27 já caíam por outro motivo. A linha 678 de test_catraca é de classe: o módulo nem carrega. A amostra não cobre as 231; a equivalência cobre.

### Rodada local
- `python3 -m unittest tests.test_selo_paralelo`: 36 testes, OK.
- `python3 -m unittest tests.test_etapa_do_brief`: 89 testes, OK.
- Os demais módulos rodaram só teste a teste, na amostra.

### Outras conferências
- Contra o PR 1953 (head 4971f372c3): os arquivos de teste são iguais; o texto do changelog é o mesmo, em arquivo com o nome desta branch.
- Simulação de merge com a origin/develop em 452dacc909: sem conflito, e nenhum dos 9 módulos mudou lá.
- Mutantes e vermelho antes do verde: não há guarda de produção nem teste novo no diff; a sabotagem acima faz o papel do vermelho.
- Há `str.replace` fora do diff nos mesmos módulos; não foram avaliados um a um e não fazem parte deste veredito.
