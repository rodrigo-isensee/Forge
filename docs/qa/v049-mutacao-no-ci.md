---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 26ca0adba3a7a407d1e66a36b112f802e1ad1650
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-mutacao-no-ci (PR 1447, revalidação E1.2156, volta 2)

Revalidação só do delta a8be3edf..26ca0adb (`forge-check parecer delta`): ci.yml (job `mutacao-lista` reprova nome fora do padrão ou em subpasta; ordem dos operandos do `if`), spec v046 (dois mutantes novos: reprova da lista e `if` do `mutacao`), `tests/test_ci_mutacao_job.py`, `tests/test_suite_partes.py` (`partir_o_ci` aceita aspas, espaço e comentário na linha do id). Responde aos achados A3 e A4 da segurança.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3: spec fora de `[A-Za-z0-9._-]` ou em subpasta reprova a lista, não some | test_nome_descartado_reprova_em_vez_de_sumir | subpasta, espaço, `$` no nome; a spec válida ao lado não mascara | passou |
| Os dois jobs de mutação só pulam no push da develop | test_os_dois_jobs_de_mutacao_so_nao_rodam_no_push_da_develop | `if` da lista e do `mutacao` | passou |
| O agregador lê o resultado dos dois jobs | test_agregador_le_o_resultado_dos_dois_jobs | `needs.*.result` e nome do check | passou |
| A4: a forma da linha do id (comentário, aspas, espaço) não esconde o job | test_f6_sondas_s2_e_s3_do_1447_o_mutante_fora_do_job_mutacao_reprova (S4 a S6) | `mutacao2: # extra`, `"mutacao2":`, `mutacao2: ` | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho a8be3edf --modulos test_ci_mutacao_job`: `vermelho: base=a8be3edfd58d head=26ca0adba3a7`; `test_nome_descartado_reprova_em_vez_de_sumir` H=ok B=falha, `test_os_dois_jobs_de_mutacao_so_nao_rodam_no_push_da_develop` H=ok B=falha; `contagem: não prova (passa na base)=8; prova (asserção)=2`. Os 8 são testes antigos do módulo; `test_agregador_le_o_resultado_dos_dois_jobs` passa na base (trava um comportamento que já existia, sem regressão).

`--modulos test_suite_partes`: `contagem: não prova (passa na base)=63`, esperado: a mudança de `partir_o_ci` e os casos S4 a S6 estão no próprio arquivo de teste, que o `--vermelho` mantém no HEAD. A prova do vermelho foi feita à mão (abaixo).

## Mutação
`bin/forge-mutante tests/mutantes/v046-ci-lote-e1.json --base a8be3edf` recusou, sem veredito: máquina acima do teto de carga (load1/nproc 1.00 contra 0.75), nada executado. A lista confere com o diff: duas linhas de guarda mudadas no ci.yml (o `exit 1` de A3, o `if` do `mutacao`), dois mutantes novos na spec; o `if` do `mutacao-lista` só inverte a ordem dos operandos (mesmo valor), coberto pelo teste de texto exato. À mão, numa cópia limpa, restaurada em seguida:
- reprova da lista (`exit 1` para `exit 0`): `test_nome_descartado_reprova_em_vez_de_sumir` cai (`FAILED (failures=3)`, um por subteste).
- `if` do `mutacao` (sem a perna da develop): `tests.test_ci_mutacao_job` cai (`FAILED (failures=2)`).
- `partir_o_ci` com a regex antiga: o teste das sondas S2 a S6 cai (`FAILED (failures=3)`, as três formas novas).
O veredito completo vem do check do CI no head: `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` pass (run 49300221392), que roda a spec inteira e reprova com sobrevivente.

## CI
`gh pr checks 1447` no head 26ca0adb (run 49300221392, `headSha` conferido): tudo pass (bateria pareceres, passos, python 3.14, verificações longas, suíte 1 a 10/10, teto de pulados, instalação, mutação lista e a perna da spec, catraca conferência), fora `bateria (espera parecer)`, pendente por esperar este parecer.

- ci: 26ca0adba3a7a407d1e66a36b112f802e1ad1650 verde

Carga (cgroup, `cpu.stat`, fim da rodada; `cpu.pressure` não existe): nr_periods 197601, nr_throttled 94145, throttled_usec 11127916973, acumulados do cgroup. Os testes locais do delta são curtos e determinísticos; a carga alta só impediu os mutantes locais, cujo veredito vem do CI.

Contagem: críticos 0, altos 0, médios 0, baixos 0. Veredito: aprovado.
