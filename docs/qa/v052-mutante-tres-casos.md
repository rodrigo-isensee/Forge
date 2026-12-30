---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: 874f360323b690cb1877b10fdd7db7c357fbf14e
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, etapa E900.1272 (PR 2027, volta 1)

afrouxamento real: sim. Em relação à base, a ferramenta aceita o que antes recusava nos três casos autorizados (decisão do dono de 30/12, item 1). Além deles, o defeito A1 deixa a isenta de uma condição que continua no código liberar a que foi removida.

- ci: 874f360323b690cb1877b10fdd7db7c357fbf14e verde
`gh pr checks 2027`: partes da suíte, mutação das quatro specs do diff, verificações e catraca (conferência) verdes; pendentes só os que esperam parecer e rótulo.

## Achados

- A1 (bloqueante) bin/forge-mutante:1007 · condição curta repetida: com a que fica no mesmo hunk da removida (linhas vizinhas) ou movida para outro, e sendo a 1.ª no arquivo, a saída aponta a que ficou: a isenta dela passa (saída 0) e a da removida é recusada. A base recusa.
- A2 (recomendado) bin/forge-mutante:1479 · `--conferir --todas` no repositório ainda sai 1 por id repetido entre partes de mesmo nome, dívida antiga (achado da rodada anterior, fora deste delta e não remedido).

## Reprodução do A1
Repositório descartável; `curto.py` commitado antes e depois, com uma isenta em `tests/mutantes/x.json` no segundo commit; `forge-mutante --cobertura --base <commit anterior>`.

Antes (a 1.ª linha fica, o `if` sai):

```
z = 1 if m else 2
if m:
    nega()
```

Depois:

```
z = 3 if m else 2
nega()
```

| Isenta (`trecho`) | Esperado | Obtido no head |
|---|---|---|
| a linha `z = 1 if m else 2` (condição que ficou) | saída 1, `apagada` | saída 0, `isenta · curto.py:1(base)` |
| o bloco `if m:` com `nega()` (condição que saiu) | saída 0, `isenta` | saída 1, `apagada · curto.py:1(base)` e `isenta velha` |

Mesmo resultado em duas outras formas:
- `if m: log(1)` e `if m: nega()` viram `if m: log(2)` e `nega()`.
- O bloco `if m:` com `log()`, seguido de `y = 0`, `w = 0` e do bloco `if m:` com `nega()`, vira `y = 0`, `w = 0`, o primeiro bloco movido para cá e `nega()` solto.

Causa provável, pelo código: `ficou.update` marca todas as ocorrências do texto no hunk, inclusive a removida, e o empate cai na 1.ª da base; a ocorrência que mudou de hunk não entra em `ficou`. O dono do conserto é o autor da branch. O teste da volta só tem a linha mexida separada da removida por `y = 0` (outro hunk), por isso passa.

## Critério → teste → resultado
Sonda: a mesma entrada na ferramenta da base (8a868fa3), na do head aprovado (a15eb834) e na do head.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Repetida, outra intocada | sonda e `test_nome_curto_repetido_so_a_isenta_da_que_saiu_vale` | hunks separados | passou: só a da que saiu vale (no head aprovado era o inverso) |
| Repetida, outra em linha mexida | sonda | mesmo hunk; hunk separado | falhou no mesmo hunk (A1); passou em hunk separado, pelo teste |
| Repetida, outra editada | sonda | mesmo hunk, com o corpo entre elas e em linhas vizinhas | passou: só a da que saiu vale; a editada pede mutante |
| Repetida, outra movida | sonda | troca de hunk | falhou (A1) |
| Repetida, sai a 1.ª e a 2.ª fica mexida | sonda | ordem das ocorrências | passou |
| Módulo comum em `tests/evals/` cobrado e alvo | sonda | `apoio.py`, `xtest_a.py`, `test_.py`, `__init__.py.py`, subpasta | passou: todos cobrados; o módulo comum pode ser alvo |
| `test_*.py` e `__init__.py` isentos | sonda | pasta `tests/evals/` direta | passou: sem cobrança e recusados como alvo |
| Três casos aceitos antes (amostra) | `tests/test_mutante_tres_casos.py` | controles de recusa | passou: 11 testes, OK |

## Cenários e resultado real
- `bin/forge-mutante --cobertura --base a15eb834e0969963fc61695a4027a561afcac493`: saída 0; as condições mudadas têm mutante declarado.
- Mutação: não rodada à mão; as specs do diff passaram no CI do mesmo sha.
- Vermelho antes do verde, contra o head aprovado (os outros 9 são testes que a rodada anterior já cobria):

```
vermelho: base=a15eb834e096 head=874f360323b6 módulos=test_mutante_tres_casos (restrito por --modulos)
tests.test_mutante_tres_casos.TresCasos.test_modulo_comum_da_pasta_de_avaliacao_segue_codigo · H=ok · B=falha · prova (asserção)
tests.test_mutante_tres_casos.TresCasos.test_nome_curto_repetido_so_a_isenta_da_que_saiu_vale · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=9; prova (asserção)=2
```
