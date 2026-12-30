---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: a15eb834e0969963fc61695a4027a561afcac493
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, etapa E900.1246 (PR 2027, três casos do forge-mutante)

afrouxamento real: sim. A ferramenta passa a aceitar o que antes recusava, nos três casos autorizados (decisão do dono de 30/12, item 1); o alcance de cada um está em "Controles que ficam mais fracos".

- ci: a15eb834e0969963fc61695a4027a561afcac493 verde
`gh pr checks 2027`: partes da suíte, mutação das duas specs do diff, verificações e catraca (conferência) verdes; pendentes só os que esperam parecer e rótulo.

## Achados

- A1 (recomendado) bin/forge-mutante:904 · condição curta de texto repetido no arquivo: a isenta tem de conter a 1.ª ocorrência (a linha apontada), mesmo quando a removida é outra; citar a que saiu dá `apagada`, citar a que ficou passa.
- A2 (recomendado) bin/forge-mutante:1473 · `--conferir --todas` no repositório ainda sai 1, com 264 linhas (na base, 1181), todas entre partes de mesmo nome, dívida antiga; o ruído cai, mas o comando não fica verde.

## Critério → teste → resultado
Sonda: a mesma entrada na ferramenta da base (8a868fa3) e na do head, em repositórios descartáveis.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caso 1, original: guarda em `tests/evals/test_x.py` | `--cobertura` e `--conferir --todas` | arquivo de avaliação | passou: cobertura 1 para 0; como alvo de mutação 0 para 2 |
| Caso 1, controle vizinho | `--cobertura` em 7 caminhos parecidos | prefixo exato `tests/evals/` | passou: todos seguem recusados |
| Caso 2, original: ternário curto removido, isenta que o contém | `--cobertura` | menos de 8 não brancos | passou: 1 para 0 |
| Caso 2, controle: condição curta repetida | `--cobertura` com 2 remoções do mesmo texto e com trecho repetido | uma condição, trecho único | passou: segue `apagada` |
| Caso 2, demais controles | sem isenta; trecho ao lado; condição nova; 8 caracteres; duas curtas e uma isenta | limite 8; uma por isenta | passou: seguem recusados |
| Caso 3, original: specs de nomes diferentes, uma fora do diff | `--conferir --base` e `--todas` | rodada | passou: 1 para 0 |
| Caso 3, controle: spec em partes | `<nome>` com `<nome>-2`; `-1` com `-2`; parte que declara o sufixo no pedido; parte editada contra a de fora | nome sem a parte | passou: seguem recusadas |
| Caso 3, controle: specs no mesmo diff | `--conferir --base` e as duas na mesma chamada | diff e chamada | passou: 1 e 2, como na base |

## Controles que ficam mais fracos
- Arquivo de avaliação: a pasta `tests/evals/` inteira, com subpasta e apoio que não é `test_*.py`, deixa de ser cobrada. Hoje só há `__init__.py` e `test_*.py`. Como alvo de mutação, passa a ser recusada (mais estrito). Mover código de produção para lá segue acusando a condição `apagada`.
- Condição curta: um trecho largo (até a função inteira) passa a liberar uma condição removida dentro dele. Cada isenta segue cobrindo uma só, com motivo. A regra das guardas de hook em `tests/catraca.py` usa a mesma análise e afrouxa junto.
- Id repetido: specs do mesmo pedido com nomes diferentes deixam de ser acusadas no `--todas` e no teste das specs reais, mesmo as duas novas no mesmo PR. No mesmo diff, quem segue recusando é o `--conferir --base` (usado pelo `forge-abrir-pr`) e a chamada com as duas. O CI roda uma spec por perna.

## Cenários e resultado real
- `bin/forge-mutante --cobertura --base 8a868fa3`: saída 0; toda condição mudada tem mutante declarado, por operando no `and` novo.
- `bin/forge-mutante --conferir --base 8a868fa3`: saída 0.
- Mutação: não rodada à mão; as duas specs do diff passaram no CI do mesmo sha.
- `ConferirIdRepetido`, `SpecsDoForge`, `ConferirTodas` e `tests.test_mutantes_id_unico`: 28 testes, OK. A suíte é a do CI.
- Vermelho antes do verde (os 3 que passam na base são os controles de recusa, e têm mutante declarado):

```
vermelho: base=8a868fa30419 head=a15eb834e096 módulos=test_mutante_tres_casos (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-tres-casos.md
contagem: não prova (passa na base)=3; prova (asserção)=6
```
