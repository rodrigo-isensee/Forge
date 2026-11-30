---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 51180c2407f1f6c05a12d8c43cbf4726e97b3785
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-seg-recomendado-fontes (E14.494, volta 1)

- ci: 51180c2407f1f6c05a12d8c43cbf4726e97b3785 verde

Delta lido com `forge-check parecer delta docs/qa/v048-seg-recomendado-fontes.md` (6ac0e921..51180c24): agents/security-engineer.md, changelog.d, docs/regras/R-SEGURANCA.md, skills/briefs-e-conferencia/autor-ate-o-merge.md, tests/test_achado_teto_doc.py.

## Achados da 1ª rodada
- A1 (frase da R-SEGURANCA a 53 palavras): resolvido; a frase virou três e `test_metricas_texto.test_nenhuma_metrica_passa_do_teto` passa, sem subir o teto.
- A2 (agente do security-engineer acima do teto): resolvido; `test_orcamento_instrucao.test_nenhum_agente_passa_do_teto` passa, sem subir o teto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As 3 fontes trazem a marca literal `não explorável:` | RecomendadoNaoExploravel.test_as_tres_fontes_trazem_o_passo_6 | texto exato por arquivo | passa; cai na base |
| Volta já aberta vale por qualquer motivo (A3 do review) | RecomendadoNaoExploravel.test_a_volta_aberta_vale_por_qualquer_motivo | `já sai por outro portão` ausente | passa; cai na base |
| Explorável segue voltando | test_so_o_revisor_marca_e_o_exploravel_segue_voltando | R-SEGURANCA | passa (guarda, passa na base) |
| Fontes não copiam a frase uma da outra | test_os_textos_nao_copiam_a_frase_um_do_outro | duplicação | passa (guarda) |
| Orçamento do núcleo e do agente | test_metricas_texto, test_orcamento_instrucao, test_jarvis_nucleo | teto de frase e de agente | passa (56 testes) |

## Execução
`bin/forge-testes --vermelho 1e2ac34505f7 --modulos test_achado_teto_doc` (saída 0):
```
RecomendadoNaoExploravel.test_a_volta_aberta_vale_por_qualquer_motivo · H=ok · B=falha · prova (asserção)
RecomendadoNaoExploravel.test_as_tres_fontes_trazem_o_passo_6 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=2
```
Local: tests.test_achado_teto_doc, test_jarvis_nucleo, test_orcamento_instrucao e test_metricas_texto: 68 testes, OK.
Mutação: sem código executável no diff (só texto e teste); n/a.
Fora do escopo, já cartão: A3 da segurança (docs/security/_modelo.md) e o aviso de máquina no `brief gerar --volta`.
