---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: dc247823bbea276634492998465e4b4d322b10d4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, etapa E900.1360 (PR 2027, volta 4)

afrouxamento real: sim. São os três casos autorizados (decisão do dono de 30/12, item 1); o risco é a ferramenta aceitar neles o que a base recusava. O delta desde 763573de só acrescenta um aviso no stderr e não muda o que é aceito ou recusado.

O A3 fechou: nos dois legítimos recusados a saída agora diz o que fazer.

## Achados

- A2 (recomendado) bin/forge-mutante:1483 · `--conferir --todas` no repositório sai 1 por id repetido entre partes de mesmo nome, dívida antiga (achado de rodada anterior, fora deste delta e não remedido).

## Entradas comparadas
Repositório descartável, `forge-mutante --cobertura --base <commit anterior>`, com a ferramenta de 763573de e a de 2fd6885f sobre a mesma entrada. Nos nove casos, o código de saída e o stdout (fora a linha `base=`) são iguais.

| Entrada | Saída | Aviso novo no stderr |
|---|---|---|
| sai a 2.ª cópia e o corpo da 1.ª muda | 1 | sim |
| sai uma de duas iguais | 1 | sim |
| saem as duas | 1 | sim |
| sem dúvida de qual saiu (sai a 2.ª) | 0 | não |
| sem dúvida (sai a 1.ª) | 0 | não |
| cópia única | 0 | não |
| condição longa repetida | 0 | não |
| isenta só de outro arquivo | 1 | não |
| sem isenta | 1 | não |

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os dois recusados dizem o que fazer | `test_na_duvida_de_qual_saiu_a_recusa_diz_o_que_fazer` e sondas | cópia editada; cópias idênticas | passou |
| Sem dúvida ou com isenta de outro arquivo, nenhum aviso | o mesmo teste e sondas | os dois operandos do `if` novo | passou |
| Aceito e recusado iguais aos de 763573de | sondas comparadas | saída e stdout | passou |
| Os dois mutantes do aviso morrem | CI, job `mutação (specs do diff)` de `tests/mutantes/v052-mutante-tres-casos.json` | um por operando | passou: job verde no head; o log não foi lido |

## Cenários e resultado real
Rodados em 2fd6885f. O head dc247823 é o merge da develop 7b8e773c sobre ele: o patch-id do diff contra a develop é o mesmo antes e depois (d7ae2e97), e os testes locais não foram refeitos.

- `python3 -m unittest tests.test_mutante_tres_casos`: 16 testes, OK.
- `bin/forge-mutante --cobertura --base ef95386e306011fdb4bda7cf8259b0d1388a4ac5`: saída 0; a condição nova aparece coberta pelos dois mutantes; nenhuma linha `sem mutante`, `apagada` ou `isenta velha`.
- Mutação: não rodada à mão; as quatro specs do diff passaram no CI do head.
- Vermelho antes do verde, contra 763573de:

```
vermelho: base=763573de3123 head=2fd6885f5a5d módulos=test_mutante_tres_casos (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-tres-casos.md, docs/qa/v052-mutante-tres-casos.md
mantidos no HEAD: tests/mutantes/v052-mutante-tres-casos.json, tests/test_mutante_tres_casos.py
tests.test_mutante_tres_casos.TresCasos.test_na_duvida_de_qual_saiu_a_recusa_diz_o_que_fazer · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=15; prova (asserção)=1
```

## CI

`gh pr checks 2027`: suíte, mutação e instalação verdes no head; faltam só o parecer e o rótulo.

- ci: dc247823bbea276634492998465e4b4d322b10d4 verde
