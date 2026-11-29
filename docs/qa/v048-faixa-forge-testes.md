---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 E14.387, revalidação da volta 1 no e75d6d3f (delta desde o 7b2b563b)

- ci: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4 verde

## Escopo do delta
`forge-check parecer delta` lista no domínio do QA: bin/forge-testes, tests/mutantes/v048-faixa-forge-testes.json, tests/test_afetados_catraca_custo.py, tests/test_forge_testes.py, tests/test_testes_tocados.py (intervalo 7b2b563b..e75d6d3f).

## CI do head
`gh pr checks` do PR 1012 (head e75d6d3f): suíte partes 1 a 5 pass, bateria (verificações longas), bateria (python 3.14), bateria (passos), bateria (pareceres), instalação, catraca (conferência e espera rótulo), teto de pulados: pass; os demais, skipping (push na develop). Nada falhando.

## Achados da 1ª rodada
| Achado | Reteste | Resultado |
|---|---|---|
| A1 test_afetados_catraca_custo.py:121 espera também test_forge_testes | `cd tests && python3 -m unittest test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado` rodado por mim: OK; a parte 5/5 do CI passou | resolvido |
| A2 (review) quem roda o módulo pelo nome entra no plano | testes e mutantes M7 e M8 abaixo | resolvido |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Quem roda o módulo pelo nome (nome seguido de ponto ou entre aspas) entra no plano | test_forge_testes.ModuloDeTesteNoDiff.test_quem_roda_o_modulo_pelo_nome_entra | `test_ab.C`, `o_test_a.C`, `test_a_b`, `test_a.py` ficam fora; `tests.test_a.C`, `'test_a'` entram | passou |
| Todo teste do repositório que roda outro pelo nome leva ao plano dele | test_testes_tocados.MapaCobreImportacaoEVarredura.test_todo_teste_rodado_pelo_nome_leva_quem_o_roda_ao_plano | mínimo de 1 ocorrência (guarda de suíte vazia) | passou |
| Expectativa do mapa de bin/forge-testes inclui test_forge_testes | test_afetados_catraca_custo.LimiteLocal.test_testes_do_arquivo_mudado | n/a | passou |

## Vermelho antes do verde (rodado por mim)
Comando: `bin/forge-testes --vermelho 7b2b563b --modulos test_forge_testes,test_testes_tocados,test_afetados_catraca_custo`, rc=0 (base = parecer da 1ª rodada, mesmo código do 7b2b563b):
```
vermelho: 3 módulos em duas cópias, em série; prazo de 600 s por módulo e cópia (teto 3600 s)
tests.test_forge_testes.ModuloDeTesteNoDiff.test_quem_roda_o_modulo_pelo_nome_entra · H=ok · B=falha · prova (asserção)
tests.test_testes_tocados.MapaCobreImportacaoEVarredura.test_todo_teste_rodado_pelo_nome_leva_quem_o_roda_ao_plano · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=230; prova (asserção)=2; pulado=1
```

## Mutantes (`bin/forge-mutante tests/mutantes/v048-faixa-forge-testes.json --base 7b2b563b`, rc=0)
```
base=7b2b563bcda696855d6f79e1c12d3af963a07fee mb=7b2b563bcda696855d6f79e1c12d3af963a07fee rev=e75d6d3fc256f32fa53f9efd91af5c077b26f4d4
M1 · morreu · bin/forge-testes:431
M2 · morreu · bin/forge-testes:375
M3 · morreu · bin/forge-testes:433
M4 · morreu · bin/forge-testes:318
M5 · morreu · bin/forge-testes:469
M6 · morreu · bin/forge-testes:435
M7 · morreu · bin/forge-testes:436
M8 · morreu · bin/forge-testes:445
```
`bin/forge-mutante --cobertura --base 7b2b563b`: coberta bin/forge-testes:436 (M7) e :445 (M8); as linhas de guarda mudadas no delta têm mutante.
