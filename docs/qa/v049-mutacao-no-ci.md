---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049-mutacao-no-ci (PR 1447, E1.1921)

## Achados
- A1 (bloqueante) bin/forge-check:12406 · "CI/mutação (specs do diff)" nunca casa: o job tem matriz e o check vivo é "mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)"; checks_ruins compara nome exato, logo "exigido, ausente" em todo PR (G3).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem spec no diff, a perna passa sem rodar e nunca fica pulada | test_sem_spec_matriz_vazia_que_passa (o passo roda de verdade) | diff sem spec; matriz de um item vazio | passou |
| Uma perna por spec, só nome válido, só PR para a develop | test_uma_parte_por_spec_e_so_nome_valido | subpasta, base homolog | passou |
| Sobrevivente reprova o job e o agregador | test_sobrevivente_reprova_o_job_e_o_agregador | sem continue-on-error nem "|| true" | passou |
| Cancelado ou pulado não é verde | test_cancelado_ou_pulado_nao_e_verde | always() no agregador, sem "skipped" de mutação | passou |
| Sem segredo, cache ou artefato | test_sem_segredo_nem_cache | permissões mínimas, spec só por env | passou |
| Agregador não afrouxa | test_agregador_nao_afrouxa | needs e exigências mantidos | passou |
| Rápida do push na develop não lê a mutação | test_rapida_do_push_na_develop_nao_le_a_mutacao | evento push | passou |
| Nome do check exigido bate com o check vivo | nenhum (lacuna) | job com matriz | FALHOU (A1) |

## Vermelho antes do verde
```
vermelho: base=e1586482a216 head=27c9c9efda95 módulos=test_ci_mutacao_job (restrito por --modulos)
revertidos à base: .github/workflows/ci.yml, bin/forge-check, changelog.d/v049-mutacao-no-ci.md
tests.test_ci_mutacao_job.MutacaoNoCi.test_agregador_nao_afrouxa · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_cancelado_ou_pulado_nao_e_verde · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_rapida_do_push_na_develop_nao_le_a_mutacao · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_sem_segredo_nem_cache · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_sem_spec_matriz_vazia_que_passa · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_sobrevivente_reprova_o_job_e_o_agregador · H=ok · B=falha · prova (asserção)
tests.test_ci_mutacao_job.MutacaoNoCi.test_uma_parte_por_spec_e_so_nome_valido · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=7
```
Os 7 testes provam os ataques. Mas eles só leem o texto do ci.yml, não o nome que o GitHub dá ao check com matriz.

## Bug A1 (alto)
- Passos: gh pr checks 1447 --json name,bucket,workflow no head. O check da mutação vem como "CI / mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)"; o ci.yml não fixa o nome por expressão, e o GitHub acrescenta o valor da matriz.
- Esperado: JOBS_DO_AGREGADOR casar o check e o forge-check pronto ficar verde com o CI verde.
- Obtido (checks_ruins com os checks vivos): "CI/mutação (specs do diff) (exigido, ausente)". A perna vazia também ganha sufixo de matriz. Todo PR reprova em G3, e test_os_jobs_do_agregador_sao_os_needs_do_job_bateria_do_ci não pega, pois só expande matrix.parte.
- Quem corrige: o autor (nome fixo do job sem sufixo de matriz, ou job agregador das pernas, mais teste que compare o nome vivo).

## Mutação e CI
O alvo é workflow, sem spec de mutante declarada; a prova é o CI dos testes acima.
CI do head: bateria (passos, pareceres, verificações, python 3.14), mutação (lista das specs), mutação (spec do diff v046), suíte 1 a 10/10 e teto de pulados passaram; só "bateria (espera parecer)" e "catraca (espera rótulo)" pendentes.

- ci: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42 verde

Contagem: críticos 0, altos 1, médios 0, baixos 0. Veredito: reprovado.
