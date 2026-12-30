---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: 763573de31236a3b4c4b1ccb573525c8e4f5146d
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, etapa E900.1303 (PR 2027, volta 3)

afrouxamento real: sim. São os três casos autorizados (decisão do dono de 30/12, item 1); o risco é a ferramenta aceitar neles o que a base recusava, e nas sondas nenhuma isenta liberou condição que continua no código.

O A1 fechou nas três formas. A reprovação vem só do critério da mensagem de recusa (A3).

## Achados

- A3 (bloqueante) bin/forge-mutante:1065 · requisito: nos dois legítimos recusados (tirar a cópia curta e mudar o corpo de outra; tirar uma de duas idênticas) a saída só diz "não cruza condição listada" e "tire da spec ou acerte o trecho". Nenhum trecho resolve, e o autor não é informado do que fazer.
- A2 (recomendado) bin/forge-mutante:1479 · `--conferir --todas` no repositório ainda sai 1 por id repetido entre partes de mesmo nome, dívida antiga (rodada anterior, fora deste delta e não remedido).

## Reprodução do A3
Repositório descartável, `forge-mutante --cobertura --base <commit anterior>`, com a isenta da condição que saiu. A base do arquivo tem `if m:` com `log()`, três linhas neutras e um segundo `if m:`.

| Entrada | Obtido no head |
|---|---|
| sai o 2.º `if m:` (`nega()`) e o corpo do 1.º vira `log(2)` | saída 1; `apagada`, `isenta velha` e, no stderr, "tire da spec ou acerte o trecho" |
| os dois são iguais (`log()`) e sai o 2.º | a mesma saída |

A recusa em si é o custo declarado no corpo do PR, e não é o achado. O corpo do PR diz como resolver o primeiro caso; quem roda a ferramenta não lê o corpo do PR.

Correção mínima, antes da linha 1069, ensaiada numa cópia descartável (os dois casos passam a mostrar o aviso, com a mesma saída 1; o caso sem dúvida segue isento e sem aviso):

```
if incerta and any(i["arquivo"] == arquivo for i in isentas):
    print(f"forge-mutante: {sem_controle(arquivo)}:{ini}(base): condição curta repetida sem como saber qual saiu não "
          "aceita isenta: se outra cópia mudou, faça essa mudança em outro PR; se são iguais, diferencie-as num PR antes",
          file=sys.stderr)
```

Pede um teste que exija o aviso nos dois casos e um mutante por operando do `if` novo. O dono é o autor da branch.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: isenta da que ficou não libera a que saiu | sonda nas três formas, na base (ef95386e), no último código lido (874f3603) e no head | linhas vizinhas; mesmo hunk; cópia movida | passou: recusada no head e na base; no código lido antes, passava |
| Legítimo de uso comum segue isento | sonda | cópia única; sai a 1.ª; sai a 2.ª; função inteira sai | passou: saída 0 nas quatro |
| Mensagem diz o que fazer nos dois recusados | sonda com stderr | cópia editada; cópias idênticas | falhou (A3) |
| Caso 1: arquivo de avaliação é teste | sonda | `tests/evals/test_x.py`; vizinho `tests/evals/apoio.py` | passou: o teste não é cobrado; o módulo comum segue sem mutante |
| Caso 2: condição curta apagada aceita isenta | sonda | vizinhos: curta nova; trecho ao lado | passou: a apagada é isenta; a nova segue sem mutante e o trecho ao lado, recusado |
| Caso 3: id repetido só entre specs que rodam juntas | sonda `--conferir --base` | `x-a` e `x-b`; vizinho `x-a` e `x-a-2` | passou: o par solto passa; as partes seguem recusadas |

## Cenários e resultado real
- `python3 -m unittest tests.test_mutante_tres_casos`: 15 testes, OK.
- `bin/forge-mutante --cobertura --base ef95386e306011fdb4bda7cf8259b0d1388a4ac5`: toda condição mudada listada tem mutante declarado; nenhuma linha `sem mutante`, `apagada` ou `isenta velha`.
- Mutação: não rodada à mão; as quatro specs do diff passaram no CI do mesmo sha.
- CI: não há `ci:` verde a gravar. `gh pr checks 2027` mostra a parte 1/10 da suíte e a `bateria` vermelhas; pela delegação, o único teste que cai é o `test_pasta_neutra_fora_do_tmpdir_do_agente`, vindo da develop, com conserto no PR 2036 (o log não foi lido aqui).
- Vermelho antes do verde, contra o último código lido (os outros 13 testes já passavam nele):

```
vermelho: base=874f360323b6 head=763573de3123 módulos=test_mutante_tres_casos (restrito por --modulos)
tests.test_mutante_tres_casos.TresCasos.test_nome_curto_com_duas_copias_tocadas_nao_aceita_isenta · H=ok · B=falha · prova (asserção)
tests.test_mutante_tres_casos.TresCasos.test_nome_curto_repetido_na_duvida_de_qual_saiu_nao_aceita_isenta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=2
```
