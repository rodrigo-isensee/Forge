---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: dbc64774a98dbad11bac89523b9b874b89d0a895
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (E14.1259) contagem de voltas pelo Histórico

- ci: dbc64774a98dbad11bac89523b9b874b89d0a895 verde

Leitura do `gh pr checks 1127` no head: tudo verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo (PARECER-LE-O-CI). Não há run cancelado nem descendente do sha, então a forma "via" não se aplica. Bateria inteira não rodada aqui.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief selado apagado não baixa a contagem (VOLTA-BRIEF-SELADO-APAGADO) | test_volta_apagada_nao_baixa_a_contagem_no_gerar | arquivo ausente | passou (base: falha) |
| Duas apagadas trazem a restrição da 3.ª volta (R-QA) | test_duas_voltas_apagadas_trazem_a_restricao_da_terceira | limite 3.ª volta | passou (base: falha) |
| A conferência conta as apagadas | test_conferencia_conta_as_voltas_apagadas | brief à mão "volta 1" | passou (base: falha) |
| Pasta no lugar do arquivo | test_selado_ilegivel_conta_como_volta | não é arquivo regular | passou (base: falha) |
| Nome repetido no Histórico conta uma vez | test_nome_repetido_no_historico_conta_uma_vez | duplicata | passou (base: falha) |
| Selo de outra branch segue fora | test_selado_presente_de_outra_branch_segue_fora | legível de outra branch | passou (controle, passa na base) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_volta_conta_pelo_historico`, rodado por mim):

```
vermelho: base=bbba7728b60b head=dbc64774a98d módulos=test_volta_conta_pelo_historico (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v048-volta-conta-pelo-historico.md
... test_conferencia_conta_as_voltas_apagadas · H=ok · B=falha · prova (asserção)
... test_duas_voltas_apagadas_trazem_a_restricao_da_terceira · H=ok · B=falha · prova (asserção)
... test_nome_repetido_no_historico_conta_uma_vez · H=ok · B=falha · prova (asserção)
... test_selado_ilegivel_conta_como_volta · H=ok · B=falha · prova (asserção)
... test_selado_presente_de_outra_branch_segue_fora · H=ok · B=ok · não prova (passa na base)
... test_volta_apagada_nao_baixa_a_contagem_no_gerar · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=5
```

Os 5 que falham na base falham pela asserção; o sexto é o controle declarado.

Mutantes (uma chamada por spec, pois o `forge-mutante` recusa pedidos diferentes juntos; `--processos 3`), todos saída 0:

```
v048-volta-conta-pelo-historico: M1 morreu bin/forge-check:5151 · M2 morreu :5151 · M3 morreu :5148 · M4 morreu :5147
v048-volta-selada (realinhado): M1 :5136, M2 :5147, M4 :5148, M5 :5195, M6 :5383, M7 :5370, todos morreram
v0480-g1-1-uma-volta-3 (realinhado): M16 :5158, M18 :5157, M19 :5148, M20 :9982, M22 :5159, todos morreram
```

Cobertura (`bin/forge-mutante --cobertura --base bbba7728b60b`): as linhas de guarda mudadas, 5149 (M3, M4, M19) e 5151 (M1), constam como cobertas. Nenhuma linha de guarda ficou sem mutante.

Bordas conferidas: brief selado apagado (test 1, 2, 3), pasta no lugar do arquivo (test 4), nome repetido no Histórico (test 6, M4), selo de outra branch (test 5, controle). Comportamento observado: o selado apagado ou ilegível conta como volta do item mesmo que fosse de outra branch, porque a `Branch:` é desconhecida. É falha fechada por desenho (a contagem nunca baixa), sem defeito.
