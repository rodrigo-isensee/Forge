---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-suite-314-na-develop
commit: 6cf8e88c0d310cd7f321d2687115e7df04826f81
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, suíte no Python 3.14 a cada PR mesclado na develop (PR 2047)

- ci: 6cf8e88c0d310cd7f321d2687115e7df04826f81 verde

afrouxamento real: não. Nenhum check exigido, job ou rodada do agendamento sai. A afirmação retirada em `tests/test_suite_partes.py` (o Diário sem evento de PR) dá lugar a uma mais estreita: só `closed` com base develop, sem `pull_request_target`. O que muda de alcance: o job `cartao`, o único com escrita (issues), agora também roda em evento de PR, e só com o PR mesclado. A troca de `assertIn` por contagem exata de `ref: develop` aperta.

## Achados
- A1 (recomendado) .github/workflows/diario.yml:25 · os grupos `junta` e `dia` agora rodam em paralelo; se os dois jobs `cartao` buscarem a issue ao mesmo tempo sem nenhuma aberta, saem duas. Lido no yml, não reproduzido.

## Critério → teste → resultado
| Critério (E900.1458) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR mesclado na develop roda a suíte | `test_dispara_no_fechamento...`, `test_na_juncao...`, `test_testa_o_commit_da_juncao` | evento, commit da junção | passou |
| PR fechado sem merge não roda nem abre aviso | `test_na_juncao...`, `test_o_aviso_abre...`, `test_pr_fechado...` | `merged` falso | passou |
| PR para outra base não roda | `test_dispara...`, sondas S1 e S2 | `branches: [develop]` | passou |
| Cópia de fora do repositório | leitura do yml | token só de leitura | passou por leitura |
| Agendamento diário roda tudo | `test_na_juncao...`, `test_o_aviso_abre...`, sonda S4 | `schedule` e disparo à mão | passou |
| Vermelho no 3.14 abre o aviso, com o nome da rodada | `test_o_aviso_abre...`, `test_diario_alerta_e_pacotes` | issue aberta ou não | passou |
| Testes novos falham na base | `forge-testes --vermelho` | n/a | passou |

## Leitura do workflow
- `pull_request` `closed` com `branches: [develop]`: PR de outra base não dispara. Fechado sem merge dispara o run, com os quatro jobs pulados.
- PR de fork mesclado roda a suíte no commit já mesclado, sem segredo e com token só de leitura; o `cartao` não consegue abrir a issue (o cabeçalho do yml declara). O vermelho fica no run e na rodada do dia.
- O aviso é um por vez: com issue aberta pelo próprio fluxo, o vermelho seguinte comenta nela. O corpo traz a URL da rodada, não o número do PR; a página da rodada leva ao PR.
- Fora do texto de E900.1439 (push na develop): o autor usou o fechamento do PR, para o merge seguinte não esperar. O `forge-fechar` lê só runs de `push` na espera (`bin/forge-fechar:2091`).
- Junção feita com o `GITHUB_TOKEN` não dispara o evento (ressalva já gravada no pedido, 12:19).
- Não se prova antes do merge: o disparo real no GitHub. O primeiro merge depois deste é a prova.

## Sondas
- S1 · `branches: [develop, main]` numa cópia · espera: teste cai · obtido: caiu, 1 falha
- S2 · linha `branches` removida · espera: teste cai · obtido: caiu, 1 falha
- S3 · `if` da suíte sem o operando `merged` · espera: teste cai · obtido: caiu, 1 falha
- S4 · `if` da suíte sem o operando do agendamento · espera: teste cai · obtido: caiu, 1 falha
- S5 · os 2 testes mudados de `test_suite_partes` com o `diario.yml` da base · espera: falham · obtido: 2 falhas

## Vermelho antes do verde
`forge-testes --vermelho 38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b --modulos test_ci_suite_314` (rodada como root):

```
vermelho: base=38a4e64fbbc0 head=6cf8e88c0d31 módulos=test_ci_suite_314 (restrito por --modulos)
revertidos à base: .github/workflows/ci.yml, .github/workflows/diario.yml, changelog.d/v052-ci-suite-314-na-develop.md
mantidos no HEAD: tests/mutantes/v0481-f6-ci-uma-vez-2.json, tests/mutantes/v0481-f6-ci-uma-vez.json, tests/mutantes/v049-diario-mutantes-matriz.json, tests/mutantes/v052-ci-suite-314.json, tests/test_ci_suite_314.py, tests/test_suite_partes.py
tests.test_ci_suite_314.SuiteNaJuncaoDaDevelop.test_dispara_no_fechamento_do_pr_e_nao_no_push_que_o_merge_espera · H=ok · B=falha · prova (asserção)
tests.test_ci_suite_314.SuiteNaJuncaoDaDevelop.test_na_juncao_so_a_suite_roda_e_no_dia_roda_tudo · H=ok · B=falha · prova (asserção)
tests.test_ci_suite_314.SuiteNaJuncaoDaDevelop.test_o_aviso_abre_so_quando_o_que_rodou_quebrou · H=ok · B=falha · prova (asserção)
tests.test_ci_suite_314.SuiteNaJuncaoDaDevelop.test_pr_fechado_sem_merge_e_o_dia_nao_trocam_a_rodada_da_juncao · H=ok · B=erro · prova (API ausente)
tests.test_ci_suite_314.SuiteNaJuncaoDaDevelop.test_testa_o_commit_da_juncao · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=2; prova (asserção)=3
```

Os testes tocados (`test_ci_suite_314`, `FiacaoDoCI`, `test_diario_*`): 44 rodados, OK.

## Mutação
`bin/forge-mutante tests/mutantes/v052-ci-suite-314.json`:

```
forge-mutante: pedido=v052-ci-suite-314 rev=6cf8e88c0d31 spec=5db97c39c883b6aabf404720b861e2e1c75906242e040a16bf097e8d2c173a78
M1 · morreu · .github/workflows/diario.yml:15
M2 · morreu · .github/workflows/diario.yml:14
M3 · morreu · .github/workflows/diario.yml:31
M4 · morreu · .github/workflows/diario.yml:76
M5 · morreu · .github/workflows/diario.yml:100
M6 · morreu · .github/workflows/diario.yml:176
M7 · morreu · .github/workflows/diario.yml:176
M8 · morreu · .github/workflows/diario.yml:41
M9 · morreu · .github/workflows/diario.yml:25
```

As specs antigas realinhadas passaram no check `mutação (specs do diff)` do mesmo head.

## CI
`gh pr checks 2047` no head: jobs concluídos e verdes (10 partes no 3.12, passos, instalação no 3.14, mutação, catraca); pendentes só os status `bateria (espera parecer)` e `pareceres`.
