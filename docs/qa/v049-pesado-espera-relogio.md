---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 313f9b1e31a2c814fe9ea82f89f4a6835707382f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-pesado-espera-relogio (E1.68, PR 1162, revalidação do delta da volta 2 E1.65, head 313f9b1e)

- ci: 313f9b1e31a2c814fe9ea82f89f4a6835707382f verde (run 47243268813 concluído com sucesso no head 313f9b1e; a parte 2/10 da suíte caiu na primeira passada e passou no rerun do mesmo run, sem mudança de código; `bateria` e `catraca` ficam fora da conta). O descendente 48428e57 só toca docs/reviews e docs/security.
- suíte: não rodada aqui (ordem do dono); vale o CI acima. Os testes de `tests/test_hooks_pesado.py` já passaram no parecer anterior (e22da1dc, rc=0, 17 testes) e o delta desta volta só toca a spec de mutantes.

Delta lido por `forge-check parecer delta` (e22da1dc..313f9b1e): só `tests/mutantes/v049-pesado-espera-relogio-2.json`, com M19 a M22 sobre as guardas de `texto_do_c` (E1.20). O código de produção e os testes não mudaram; os critérios e a tabela critério → teste → resultado do parecer anterior seguem valendo (casca com opção antes do `-c` pesa; sem texto do `-c` segue leve; script segue leve; ids de mutante únicos nas specs).

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O laço de `texto_do_c` lê até a última palavra | `test_casca_com_opcao_junta_ou_longa_pesa` (M19) | texto do `-c` como última palavra | ok, mutante morreu |
| Só o `--` isolado encerra as opções | `test_casca_com_opcao_mais_ou_junta_antes_do_c_pesa`, `test_casca_sem_texto_do_c_segue_leve` (M20) | `--` | ok, mutante morreu |
| Sem `c`, palavra que não é opção não é texto | `test_casca_sem_texto_do_c_segue_leve` (M21) | script no lugar do `-c` | ok, mutante morreu |
| Opção longa lida à parte da curta | `test_casca_com_opcao_mais_ou_junta_antes_do_c_pesa` (M22) | `--rcfile x` | ok, mutante morreu |

## Mutantes do delta (carga 7,99 na hora, abaixo de 8)
`bin/forge-mutante tests/mutantes/v049-pesado-espera-relogio.json tests/mutantes/v049-pesado-espera-relogio-2.json --base e22da1dc2fae24d38e02232f899855df1af715d4`: rc=0; M19 morreu (pesado.py:338), M20 (340), M21 (343), M22 (345), junto dos M9 a M18 relidos.
`bin/forge-mutante --cobertura --base 80c46489ecd213bdbc29525e7b9fc54e94f1efba`: nenhuma linha "sem mutante"; as linhas 337 a 349, 363, 366, 523 e 534 saem "coberta". Só os avisos "spec editada" das specs v0442 e v048, herdadas e fora do delta.
Vermelho antes do verde: não rodado (ordem do dono); os mutantes mortos provam que os testes caem sem a guarda.
