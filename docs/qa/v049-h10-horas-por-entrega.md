---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 122a0aac866982044fe94bf9cac7d09e28508222
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 H10, horas de uma entrega grande em partes (PR 1494, E1.2227)

- ci: 122a0aac866982044fe94bf9cac7d09e28508222 verde
`gh pr checks 1494` no head: todos concluídos e verdes (suíte 10 partes, instalação, mutação das specs do diff, teto de pulados, catraca e conferência); só `bateria (espera parecer)` pendente, que espera este parecer.

## Achados
- A1 (recomendado) bin/forge_voltas.py:175 · o padrão `-p([1-9])` aceita `-p0` como parte e ignora `-p10`; nenhum teste fixa os dois (trocar `[1-9]` por `[0-9]` sobrevive). Um teste de `ENT-P0` e `ENT-P10` fixa o limite do desenho (n de 1 a 9); vira cartão.

## Escopo testado
Diff do PR contra a base: a função pura nova de horas da entrega, 13 testes, a spec de 16 mutantes e o fragmento do changelog. A ligação em `voltas --tempo` e o caso 10 do desenho (linha `tempo:` idêntica) ficam fora, declarados no próprio PR (outro item).

## Critério → teste → resultado (casos do desenho)
| Caso do desenho | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 parede até a última parte | test_1 | maior fim entre as partes | passou |
| 2 parte antes da mãe abre | test_2 | início é o mínimo do grupo | passou |
| 3 parte aberta | test_3 | todos os campos caem, nunca parcial | passou |
| 4 sem partes e casamento exato | test_4 | `ENT-EXTRA`, `ENTX-P1`, `ENT-P1X` não contam | passou |
| 5 espera do dono | test_5 | fase não visitada soma 0 | passou |
| 6 fim na primeira chegada | test_6 | trecho depois da chegada fica fora | passou |
| 7 linha de registro | test_7 | `-` não abre nem fecha | passou |
| 8 início igual ao fim | test_8 | só a parede cai | passou |
| 9 fase em uma só parte | test_9 | soma 12 min, outra parte soma 0 | passou |
| 11 trecho do dono aberto na chegada | test_11 | fica fora | passou |
| 12 lacuna e última parte invisível | test_12 (dois) | limite declarado | passou |
| esforço sem tempo ativo | test_esforco_sem_tempo_ativo | cai sozinho, a parede segue | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 614739fadadf76fc2169927673932cd9be223e16 --modulos test_voltas_entrega`:
```
vermelho: base=614739fadadf head=122a0aac8669 módulos=test_voltas_entrega (restrito por --modulos)
revertidos à base: bin/forge_voltas.py, changelog.d/v049-h10-horas-por-entrega.md
mantidos no HEAD: tests/mutantes/v049-h10-horas-por-entrega.json, tests/test_voltas_entrega.py
contagem: prova (API ausente)=13
```
Os 13 testes passam no head e caem na base com erro de API ausente (a função não existe), o único vermelho possível de função nova; o verde vem com as asserções de valor, provadas pelos mutantes abaixo. Os 13 testes à mão no head: o módulo `tests.test_voltas_entrega` pelo unittest (sem `-I`), 13 testes, OK.

## Cada nao-medido provado
- `sem-partes`: test_4 (também por casamento exato).
- `parte-aberta:<ID>`: test_3, com o conjunto de campos igual a `CAMPOS_DA_ENTREGA`.
- `parte-sem-movimento:<ID>`: test_12 (lacuna); o limite da última parte invisível, no segundo test_12.
- `sem-intervalo`: test_8, só a parede cai e `autor`, `esforco` ficam 0.
- `sem-tempo-ativo:<ID>`: test_esforco, só o esforço cai.
Nenhum caminho devolve 0 no lugar de dado ausente: provado pelos mutantes que trocam a guarda.

## Mutantes (`bin/forge-mutante tests/mutantes/v049-h10-horas-por-entrega.json`, depois de recusa por carga, repetido até a máquina ter folga)
```
forge-mutante: pedido=v049-h10-horas-por-entrega rev=122a0aac8669 spec=c98801cd2d1a8f772f941abc2daf03f6008c62b8ff534334bbdc0e291ac95f74
forge_voltas.py:162, 173, 176, 177, 178 (guarda de lacuna), 179, 182, 183, 185, 190, 191, 192, 195, 196: morreu, por falha de asserção
forge_voltas.py:193 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
forge_voltas.py:178 (guarda de sem-partes) · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
```
16 de 16 mortos, nenhum sobrevivente. `--cobertura --base 614739fa` lista toda linha de guarda do diff como coberta por mutante declarado.

Os dois que morrem por erro, julgados:
- Linha 193 (fase não visitada vira `nao-medido`): o mutante divide a string por 60 e quebra com TypeError antes de devolver valor; o erro é defeito do mutante, não prova do teste. Refeito à mão com a troca fiel (`segundos[f]` se visitada, senão `nao-medido:...`), o mutante cai por falha de asserção em três testes (os de dono aberto na chegada, espera do dono e início igual ao fim). A guarda está protegida por asserção; aceito.
- Linha 178 (tirar a guarda de `sem-partes`): sem a guarda o código só pode terminar em ValueError no `max` de um dicionário vazio, então não existe versão do mutante que devolva valor errado; o erro do teste é a única morte observável e é legítima (o comportamento muda de `nao-medido:sem-partes` para exceção, e o teste 4 a acusa). Aceito.

Mutantes extras à mão fora da spec, sobre o head, em cópia descartável: início como máximo (cai em 5 testes), esforço como máximo em vez de soma (cai), parede até a primeira parte (cai em 4), troca de `[1-9]` por `[0-9]` (sobrevive, A1). Dois equivalentes aceitos: contar partes pelo maior n em vez de `len` (com lacuna a entrega já saiu antes) e o `tempo_ativo` sobre os movimentos sem o corte (a função já descarta o que passa do fim).

## Janela de carga
Cgroup sem `cpu.pressure`; `cpu.stat` no início: usage_usec 116951100598, nr_throttled 170687; no fim: usage_usec 117494836307. O `forge-mutante` recusou por carga (teto 0,75) antes da rodada; a que valeu rodou com folga (load1/nproc 0,00).

## Cenários e resultado real
Função pura, sem E2E, API, tela ou permissão: acessibilidade e permissão não se aplicam. Entradas inválidas e bordas cobertas acima (vazio, lacuna, casamento exato, hora repetida); falha de dependência coberta pelo `tempo_ativo` falso. A suíte inteira ficou no CI do head, não rerrodada.
