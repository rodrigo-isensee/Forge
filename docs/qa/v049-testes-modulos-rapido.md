---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-modulos-rapido
commit: 71c88ed2b631d061dfc87babe27f0db0d83c87e5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.234, PR 1188): modulos_do_teste sem varredura quadrática, mesmo plano

Aprovado no head 71c88ed2. Sem achado.

- ci: 71c88ed2b631d061dfc87babe27f0db0d83c87e5 verde

## Critério → teste → resultado
| Critério (obrigação do E1.226) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O plano de tocados reais não muda com o cache e a substring | PlanoSemVarreduraQuadratica.test_o_plano_de_tocados_reais_e_o_mesmo_da_varredura_antiga | plano dirigido (não cai no completo); mais de 3 módulos para test_forge | passou |
| Texto sem o nome não chega à regex e não cita | test_texto_sem_o_nome_nao_chega_a_regex | texto sem o nome | passou |
| varrem e importados saem uma vez por texto em dois planos | test_varrem_e_importados_saem_uma_vez_por_texto_em_dois_planos | 4 textos, 4 buscas, 4 misses | passou |
| Só entra no varrem o texto que varre tests/ | ModuloDeTesteNoDiff.test_roda_ele_quem_o_importa_e_quem_varre_tests_sem_os_outros | condição invertida | passou |

## Vermelho antes do verde
Execução local (carga 5,4): `bin/forge-testes --vermelho c23c9891a22c076450238fbc09fbe0348728ffc8 --modulos test_forge_testes`, rc=0:
`vermelho: base=c23c9891a22c head=a83af2ba47cf módulos=test_forge_testes (restrito por --modulos)` (código igual ao do 71c88ed2; o delta é só docs).
- test_o_plano_de_tocados_reais_e_o_mesmo_da_varredura_antiga · H=ok · B=erro · prova (API ausente)
- test_texto_sem_o_nome_nao_chega_a_regex · H=ok · B=falha · prova (asserção)
- test_varrem_e_importados_saem_uma_vez_por_texto_em_dois_planos · H=ok · B=erro · prova (API ausente)
- contagem: não prova (passa na base)=18; prova (API ausente)=2; prova (asserção)=1

## Mutação
`bin/forge-mutante tests/mutantes/v049-testes-modulos-rapido-2.json`, rc=0 (a linha `pesado: semáforo indisponível` é do sandbox):
- M1 · morreu · bin/forge-testes:488
- M2 · morreu · bin/forge-testes:488
- M3 · morreu · bin/forge-testes:476
- M4 · morreu · bin/forge-testes:479

Lista conferida contra o diff: guardas mudadas são a substring, o cache do varrem e a condição do varrem; o cache de `importados` é coberto pelo teste de misses (4). Nenhum sobrevivente.

## Teste dirigido
`python3 -m unittest tests.test_forge_testes.PlanoSemVarreduraQuadratica tests.test_forge_testes.ModuloDeTesteNoDiff`: 14 testes, OK. Suíte inteira não rodada aqui; o CI do head (runs CI, Catraca, Obsoletas do 71c88ed2) concluiu success; o descendente a83af2ba (só docs/reviews e docs/security) também fechou verde, com a bateria exigindo este parecer.
