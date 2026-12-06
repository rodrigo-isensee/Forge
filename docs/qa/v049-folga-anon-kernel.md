---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 1406d4e041b0ef18b145f18485291d8068e35636
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-folga-anon-kernel (E1.600, PR 1264)

- ci: 1406d4e041b0ef18b145f18485291d8068e35636 verde

Obrigação: a folga do cgroup é `memory.max` menos (`anon` + `kernel`) de `memory.stat` (E1.592); sem os dois legíveis vale a conta antiga.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| folga = max − (anon+kernel), cache ativo não ocupa | test_cache_ativo_grande_nao_ocupa | cache ativo grande | passou; cai na base |
| anon+kernel perto do teto barra mesmo com current baixo | test_anon_mais_kernel_perto_do_teto_barra_mesmo_com_current_baixo | próximo do teto | passou; cai na base |
| acima do teto dá 0 | test_anon_mais_kernel_acima_do_teto_da_zero | acima do teto | passou; cai na base |
| campo faltando (kernel / anon) | test_sem_kernel_vale_a_conta_antiga, test_sem_anon_vale_a_conta_antiga | KeyError | passou |
| valor não inteiro | test_campo_ilegivel_vale_a_conta_antiga | ValueError, anon e kernel | passou |
| sem memory.stat / sem memory.max | test_sem_memory_stat_vale_a_conta_antiga_sem_desconto, test_sem_memory_max_nao_ha_folga | arquivo ausente, "max" | passou |

## Vermelho antes do verde
```
vermelho: base=ce25daf5c405 head=4fe125aa852b módulos=test_folga_anon_kernel (restrito por --modulos)
revertidos à base: bin/forge-testes, bin/forge_apoio_testes.py, changelog.d/v049-folga-anon-kernel.md
...test_anon_mais_kernel_acima_do_teto_da_zero · H=ok · B=falha · prova (asserção)
...test_anon_mais_kernel_perto_do_teto_barra_mesmo_com_current_baixo · H=ok · B=falha · prova (asserção)
...test_cache_ativo_grande_nao_ocupa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=5; prova (asserção)=3
```
Os 5 que passam na base são os de recuo (conta antiga preservada), esperados: guardam que o conserto não mudou o comportamento sem dado.

## Cobertura das linhas mudadas
Todas as ramificações novas têm teste: caminho `anon`+`kernel`, `except KeyError` (campos ausentes), `except ValueError` (valor ilegível), `max(0.0, …)` (acima do teto). Sem linha descoberta. O mapa do `forge-testes` inclui o módulo novo (conferido em `test_testes_tocados`).

## Execução
- Afetados por caminho (`forge-testes --afetados bin/forge_apoio_testes.py tests/test_folga_anon_kernel.py`, FORGE_SUITE_PROCS=1): 519 testes; nenhuma falha em `test_folga_anon_kernel` nem em `test_testes_tocados`. Houve 39 falhas locais, as que o log mostra em `test_forge_mutante` (testes que rodam mutantes em cópias, na sandbox desta máquina), sem relação com o diff; o CI do mesmo sha passa a suíte inteira (10 partes).
- Mutação: nenhum mutante local (é do CI); a spec `tests/mutantes/v049-folga-anon-kernel.json` tem 3 mutantes, um por guarda do diff (KeyError, ValueError, kernel contado), cada um com teste que o mata.

## Revalidação da volta 1 (E1.627, delta 4fe125aa..61bcad6e)
Domínio lido por forge-check parecer delta: bin/forge_apoio_testes.py, tests/test_folga_anon_kernel.py, tests/mutantes/v049-folga-anon-kernel.json, changelog.d. A conta nova é anon + shmem + (kernel - slab_reclaimable); campo ausente, ilegível, negativo ou slab maior que kernel cai na conta antiga. Os achados da segurança (S1 a S5) viraram os testes test_sonda_s2 a s5 e test_shmem_ocupa_e_slab_recuperavel_grande_nao.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| shmem ocupa, slab recuperável não | test_shmem_ocupa_e_slab_recuperavel_grande_nao, test_sonda_s2_shmem_nao_vira_folga | shmem grande, slab grande | passou; cai na base |
| sem shmem ou slab_reclaimable | test_sem_shmem_ou_sem_slab_recuperavel_vale_a_conta_antiga | KeyError dos campos novos | passou; cai na base |
| slab maior que kernel | test_slab_recuperavel_maior_que_kernel_vale_a_conta_antiga | slab além do kernel | passou; cai na base |
| campo forjado ou negativo | test_sonda_s4_forjado_nao_afrouxa_alem_da_base | negativo em anon, shmem, slab | passou; cai na base |
| sem stat ou anon ilegível igual à base; teto do MemAvailable | test_sonda_s3_sem_stat_ou_campo_ilegivel_igual_a_base, test_sonda_s5_medir_nao_passa_do_memavailable | recuo | passou; de recuo, passa na base como esperado |

Vermelho antes do verde (FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 4fe125aa852b90cb4cacc40db60bc35e6464b927 --modulos test_folga_anon_kernel): vermelho: base=4fe125aa852b head=61bcad6e4366; prova (asserção)=5, não prova (passa na base)=10 (os de recuo e as sondas S3 e S5, que guardam o não afrouxar).

Mutantes: a lista M1 a M7 cobre cada linha de guarda do diff (except dos quatro campos, o teste de negativo, slab maior que kernel e as parcelas shmem, kernel e slab da soma). Conferi à mão que o teste de cada mutante falha sob a troca. Rodada local não feita (mutantes no CI, ordem do brief).

Execução: python3 -m unittest tests.test_folga_anon_kernel: 15 testes, OK. Sem defeito novo no delta.

CI do head: a bateria (10 partes da suíte, python 3.14, instalação, pulados) está verde no 61bcad6e. A catraca e a catraca (conferência) estão vermelhas e bateria (espera parecer) pendente; a catraca só esperava o rótulo afrouxa-regra do dono (já no PR) e se reexecuta depois (R-TETO).

## Revalidação da volta 2 (E1.651, delta 61bcad6e..1406d4e0)
Domínio lido por forge-check parecer delta: só tests/test_folga_anon_kernel.py (6 linhas). O teste da sonda S5 perdeu o skipTest("sem /proc/meminfo") e a pasta temporária do setUp virou TemporaryDirectory com addCleanup(pasta.cleanup). Código de produção e spec de mutantes não mudaram no delta.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S5: medir() com memory.stat forjado não passa do MemAvailable, sem pulo | test_sonda_s5_medir_nao_passa_do_memavailable | anon negativo (-20 GiB), /proc real | passou, roda sem pulo; de recuo, passa na base como esperado |
| pasta temporária removida ao fim | setUp com addCleanup | vazamento na pasta temporária | passou, sem sobra |

- Achados da volta 1 (skipTest na S5 e pasta sem limpeza): fechados. O grep de skip em tests/test_folga_anon_kernel.py volta vazio.
- Execução: python3 -m unittest tests.test_folga_anon_kernel -v: 15 testes, OK, a S5 entre eles, 0 pulados.
- Pulos: o teto de pulados do CI no 1406d4e0 fechou verde com a soma das 10 partes em 1 pulado, igual ao teto_pulados (1) de tests/config.json; as ocorrências de skipTest( em tests/ caíram de 66 para 65. Não reproduzi o número 41 do brief por nenhuma contagem (o brief não define o que conta); o teto do CI, que é o controle da regra, passa.
- Defeito novo no delta: nenhum. A volta não toca a lógica da folga; só retira um pulo e limpa um recurso.
- CI do Revisar-sha 1406d4e0: CI (bateria, 10 partes, python 3.14, instalação, teto de pulados), Catraca e Obsoletas concluídos em success. Os commits seguintes (7aae0e0f, 074ffb4e) só mexem em docs/reviews/ e docs/security/.
