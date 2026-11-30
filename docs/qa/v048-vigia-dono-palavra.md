---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-dono-palavra
commit: d6905e91d357a88b3b401dafbcdccd48d8d95a1c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: VIGIA-DEPENDE-DONO-PALAVRA (v048 E14.659)

- ci: d6905e91d357a88b3b401dafbcdccd48d8d95a1c verde

Observação: não havia parecer de QA anterior deste pedido na branch nem no remoto, então não há achado bloqueante anterior a conferir; o parecer cobre o diff 89c8f592..d6905e91 inteiro (escopo completo).

## Critério → teste → resultado
| Critério (E14.592) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pedaço de palavra não é marca ("esperado", "independe de", "desbloqueado", "depois") | `DependeDoDonoPalavra.test_pedaco_de_palavra_nao_e_marca` | substring dentro de palavra | passou |
| Marca negada não vale ("não depende", "nao espera", "nunca bloqueado", "não-bloqueado", "não mais espera") | `DependeDoDonoPalavra.test_marca_negada_nao_conta` | negação com e sem acento, hífen, intercalada | passou |
| Marca inteira conta, inclusive depois de uma negada | `DependeDoDonoPalavra.test_marca_inteira_conta_mesmo_depois_de_uma_negada` | caixa, negada seguida de marca válida | passou |
| M4 do `v0480-vigia-time-parado` alinhado ao trecho novo | mutante M4 | trecho `de` existe no código | morreu |

## Vermelho antes do verde
`bin/forge-testes --vermelho 89c8f592104c5bec01390307e2f13b941bee862f --modulos tests.test_vigia` (rc=0):
- `vermelho: base=89c8f592104c head=d6905e91d357 módulos=test_vigia (restrito por --modulos)`
- `test_marca_negada_nao_conta · H=ok · B=falha · prova (asserção)`
- `test_pedaco_de_palavra_nao_e_marca · H=ok · B=falha · prova (asserção)`
- `test_marca_inteira_conta_mesmo_depois_de_uma_negada · H=ok · B=ok · não prova (passa na base)`: teste de não regressão (a marca inteira já contava), esperado.
- `contagem: não prova (passa na base)=21; prova (asserção)=2`

## Mutantes
- `bin/forge-mutante tests/mutantes/v048-vigia-dono-palavra.json`: M1 morreu, M2 morreu (hooks/vigia.py:638).
- `bin/forge-mutante tests/mutantes/v0480-vigia-time-parado.json`: M1 a M8 morreram (M4 em hooks/vigia.py:638).
- `bin/forge-mutante --cobertura --base 89c8f592104c5bec01390307e2f13b941bee862f`: `coberta · hooks/vigia.py:638 · v048-vigia-dono-palavra:M1, M2 · v0480-vigia-time-parado:M4`; a única condição mudada tem mutante.

## Execução local (ordem do dono 29/11 20:51)
`python3 -m unittest tests.test_vigia tests.test_vigia_parado`: 45 testes, OK. Resto da suíte, no CI.

## CI
`gh pr checks 1042` no head d6905e91: todos os checks concluídos verdes (suíte 1/5 a 5/5 python 3.12, python 3.14, instalação, teto de pulados, árvore já provada, catraca, catraca (conferência), bateria pareceres/passos/verificações longas/espera parecer); os `skipping` são só de push na develop.
