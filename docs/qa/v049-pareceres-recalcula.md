---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: d43cc36bee3680e7f5a586bdd5fa995d443c9b64
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, E1.2302 (PR 1501: revalidação do delta da volta E1.2290)

- ci: d43cc36bee3680e7f5a586bdd5fa995d443c9b64 verde via 49312fdbf6f60c0a2d646ef40f03e9819e15d2de

O descendente 49312fdb difere do Revisar-sha só em `docs/reviews/v049-pareceres-recalcula.md` (G3.7). `gh pr checks 1501` no head: tudo verde, inclusive as duas `mutação (specs do diff)`, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Delta testado (`forge-check parecer delta`, 5c29fa39..d43cc36)
`pareceres.yml` (PR por `commits/<sha>/pulls`, run pelo `head.sha` do PR, aviso no run em andamento), `tests/test_pareceres_recalcula.py`, as duas specs de mutantes e o changelog.

## Resolução dos achados da rodada anterior
- A1 resolvido: o `gh` falso só responde ao run pelo `head_sha=$HEAD` do PR; `test_status_no_commit_ancestral...` afirma que nenhuma chamada usa o sha do status. Cai na base (abaixo) e o mutante da linha 60 (volta ao `$SHA`) morre.
- A2 resolvido: ids próprios das duas specs, sem repetir os de outras specs; `bin/forge-mutante --conferir --base 8790562b` sai limpo ("o trecho de cada spec do diff está no lugar").
- A3 (recomendado) resolvido: quatro mutantes novos cobrem cada guarda nova; `--cobertura --base 5c29fa39` lista as linhas 58, 59, 60 e 63 como cobertas.

## Vermelho antes do verde
`bin/forge-testes --vermelho 5c29fa39 --modulos tests.test_pareceres_recalcula,tests.test_pareceres_recalcula_jq`:
```
vermelho: base=5c29fa39dba8 head=49312fdbf6f6 módulos=test_pareceres_recalcula,test_pareceres_recalcula_jq
FiltroDoPrComJq.test_pr_aberto_do_proprio_repositorio_devolve_o_head · H=ok · B=falha · prova (asserção)
FiltroDoPrComJq.test_pr_fechado_de_fork_de_outra_base_ou_lista_vazia_nao_devolve_nada · H=ok · B=falha · prova (asserção)
PareceresRecalculaRoda.test_falha_da_api_ou_id_fora_da_forma_sai_vermelho_sem_postar · prova (asserção)
PareceresRecalculaRoda.test_parecer_verde_reexecuta_so_o_job_de_pareceres_do_ultimo_run_do_head · prova (asserção)
PareceresRecalculaRoda.test_run_em_andamento_deixa_aviso_no_log · prova (asserção)
PareceresRecalculaRoda.test_status_no_commit_ancestral_reexecuta_o_run_do_head_do_pr · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=6
```
Os 11 "passa na base" são testes que já existiam e guardam o que a volta não mudou (os estáticos, o status que não é parecer, o run sem job), mais `test_sem_pr_aberto_com_o_commit...`, que passa na base porque lá o fluxo sem PR também não posta; a guarda dele é provada pelo mutante da linha 59 (morre). Nenhum teste cai no HEAD.

## O teste jq real ainda passa
`python3 -m unittest tests.test_pareceres_recalcula tests.test_pareceres_recalcula_jq`: 17 testes, OK (jq real nos filtros do run, do job e, novo, do PR).

## Mutantes das duas specs (10)
Rodei localmente (máquina com folga: load1/nproc 0.00) `bin/forge-mutante` sobre as duas specs, no rev 49312fdbf6f6; os jobs `mutação (specs do diff)` do CI do head também fecharam verdes (o log do job não abriu no sandbox, vale o check verde):
```
mutante · morreu · .github/workflows/pareceres.yml:52
mutante · morreu · .github/workflows/pareceres.yml:54
mutante · morreu · .github/workflows/pareceres.yml:63
mutante · morreu · .github/workflows/pareceres.yml:67
mutante · morreu · .github/workflows/pareceres.yml:34
mutante · morreu · .github/workflows/pareceres.yml:17
mutante · morreu · .github/workflows/pareceres.yml:59
mutante · morreu · .github/workflows/pareceres.yml:60
mutante · morreu · .github/workflows/pareceres.yml:58
mutante · morreu · .github/workflows/pareceres.yml:58
```
Dez de dez morreram; nenhum sobrevivente.

## Critério → teste → resultado (só o que mudou)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| run do head quando o status está em ancestral | test_status_no_commit_ancestral_reexecuta_o_run_do_head_do_pr | sha do status diferente do head | passou, cai na base |
| sem PR aberto: não busca run nem posta | test_sem_pr_aberto_com_o_commit_nao_busca_run_nem_posta | lista vazia | passou |
| só PR aberto, do próprio repositório | FiltroDoPrComJq (2 testes, jq real) | fechado, fork, fork apagado, outra base, nome parecido | passou |
| API de PR falha: vermelho sem POST | test_falha_da_api_ou_id_fora_da_forma... (`pulls`) | falha da API | passou |
| run em andamento: aviso, sem POST | test_run_em_andamento_deixa_aviso_no_log | `in_progress` | passou |

## Parecer
Aprovado. A1 e A2 resolvidos, o A3 recomendado também, vermelho provado nos testes novos, jq real verde, 10 de 10 mutantes mortos e CI do head verde.
