---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promover-dryrun
commit: 12071320efb9f348992b3119168d981f9f996d03
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-fechar-promover-dryrun (E1.912, PR 1309, cartão C1)

- ci: 12071320efb9f348992b3119168d981f9f996d03 verde

O CI do head: tudo pass no `gh pr checks`, fora `bateria (espera parecer)`, pendente por desenho; os `skipping` são de push na develop.

Diff lido: `bin/forge-fechar` (+12 linhas, só no bloco `--promover --dry-run`), uma frase em `docs/fechamento-integrador.md`, módulo novo e spec de 3 mutantes. O caminho real (`promover_marca`) não está no diff.

## Critério → teste → resultado
| Ataque do cartão | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 recusa do --conferir-ref para com rc 1 e a saída dele | test_p2_que_recusa_para_com_1_e_a_saida_do_conferir_ref | rc 1, "nada foi aberto nem mesclado", sem P3, sem chamada ao gh | passou; vermelho na base |
| 2 rc 0 imprime P1 a P6 e sai 0 | test_p2_promovivel_imprime_os_seis_passos_e_sai_com_0 | sem gh | passou; vermelho na base |
| 3 sem origin/homolog local | test_sem_origin_homolog_para_com_o_fetch_que_resolve_sem_rodar_o_script | script não roda | passou; vermelho na base |
| 4 script ausente (prazo de 300 s: o timeout da `conferir_1c`, sem teste novo, como o brief) | test_script_ausente_para_com_1 | rc 1 | passou; vermelho na base |
| 5 real não muda | test_sem_dry_run_o_real_segue_parando_no_p2 | P2 no real, sem texto do dry-run | passou (guarda de regressão, passa na base) |
| 6 sha mal formado / não commit | test_sha_mal_formado_ou_sem_commit_recusa_sem_rodar_o_script, test_o_sha_e_um_blob_nao_um_commit | `f`*40 e blob | passou; vermelho na base |
| 7 só leitura | test_dry_run_nao_grava_nada | refs, árvore e ls-remote iguais, com rc 0 e 1 | passou (guarda, passa na base) |

Só leitura conferido no código: o bloco novo usa `git cat-file -e`, `git rev-parse --verify` e `conferir_1c` (timeout 300, `python3 -I`); não há `gh`, `fetch`, `push` nem merge no caminho do `--dry-run`. P3 a P6 seguem só impressos.

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_fechar_promover_dryrun` (saída 0):
```
vermelho: base=ac3cf44dc167 head=12071320efb9 módulos=test_fechar_promover_dryrun (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-promover-dryrun.md, docs/fechamento-integrador.md
contagem: não prova (passa na base)=2; prova (asserção)=6
```
Os 2 que passam na base são os ataques 5 e 7, guardas de regressão do que não deve mudar.

## Mutação
`bin/forge-mutante tests/mutantes/v049-fechar-promover-dryrun.json` (rc 0):
```
M1 · morreu · bin/forge-fechar:2113
M2 · morreu · bin/forge-fechar:2116
M3 · morreu · bin/forge-fechar:2118
```
`--cobertura --base ac3cf44d` só diz `não coberto: bin/forge-fechar` (shell não se analisa). Conferi à mão: as 3 guardas novas do diff (`cat-file`, `rev-parse origin/homolog`, `conferir_1c`) têm um mutante cada.

## Execução local
`python3 -m unittest tests.test_fechar_promover_dryrun`: 8 testes, OK. A suíte inteira ficou no CI (verde no head).
