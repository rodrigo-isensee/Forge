---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-2b
commit: cfb47498602ea9ae7d2d843909f1e47a316dce10
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.435, PR 1217, o --dry-run para no 2b como o real: FECHAR-DRYRUN-DIVERGE-DO-REAL)

- ci: 8752c68d01167781988bf0934e00ca672c9c0428 verde
- detalhe do ci: check-runs do sha 8752c68d lidos por gh api: 26 concluídos, 21 success e 5 skipped (jobs de push na develop e cobertura informativa); nenhum failure. `bateria (espera parecer)` pendente, como esperado.

## Achados da rodada 1 (A1 resolvido na rodada 2)
- A1 (resolvido) bin/forge-fechar:1416 · As guardas novas do ensaio_2b (:1413 `sha_1c`, :1416 lista de PRs que falha, :1417 contagem que falha) não têm mutante na spec (só D2B-M1 a M4) nem teste do ramo de falha: o gh pr list que falha deixaria a lista vazia e o ensaio sairia 0 (R-QA, um mutante por linha de guarda).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com rótulo no PR aberto e a base andada, o --dry-run para com rc 1 e a frase do real, sem enviar nem mesclar | `RotuloNoDryRun.test_dry_run_com_rotulo_e_base_andada_para_como_o_real` | rótulo afrouxa-regra em melhoria/* | passou no head; cai na base 086cb87f |
| Leitura dos rótulos que falha sai com 1 | `RotuloNoDryRun.test_dry_run_leitura_dos_rotulos_falha_para` | falha fechada da leitura | passou no head; cai na base |
| Sem rótulo, ou fora de melhoria/* com rótulo, o ensaio segue com rc 0 | `RotuloNoDryRun.test_dry_run_sem_rotulo_descreve_o_2b_e_sai_0` | E8 (fora de melhoria/*) e ausência do rótulo | passou (guarda de regressão, verde também na base) |
| Base sem andar não lê o servidor | `test_fechar` do --dry-run (o `--dry-run` não fala com o servidor, `:378`) | `sha_1c` igual ao head | passou; sem teste próprio do ramo `:1413` (ver A1) |
| 2b real inalterado (rótulo para, sem rótulo traz a base) | `RotuloNo2b` (4 testes) | I-013 | passou, verde também na base (o real não mudou de comportamento) |
| Lista de PRs ou contagem da base que falha no ensaio sai com 1 | nenhum | falha fechada (:1416, :1417) | sem teste (A1); o tech-lead provou as duas por sonda, não por teste |

## Cenários e resultado real
- Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 086cb87ff25d1f91e7dd01c4149c4a38b3febb13 --modulos tests.test_fechar_rotulo_perdido`, cópia do QA): `vermelho: base=086cb87ff25d head=8752c68d0116`; reverteu à base `bin/forge-fechar`, o fragmento do changelog e `docs/fechamento-integrador.md`. `prova (asserção)=2` (os dois testes de parada do `RotuloNoDryRun`), `não prova (passa na base)=9` (o terceiro do `RotuloNoDryRun` é guarda de regressão, e os 8 de `RotuloNo2b` e `RotuloPerdidoNo4` existiam e valem para o real).
- Afetados no head (sem `-I`, o módulo carrega `tests` do diretório atual): `python3 -m unittest tests.test_fechar` · `Ran 116 tests in 119.381s · OK`; `tests.test_fechar_rotulo_perdido`: 11 testes, OK (no vermelho acima).
- Mutantes D2B-M1 a M4 (`tests/mutantes/v049-fechar-dryrun-2b.json`): não rodados nesta máquina; ficam para o CI diário (ordem do dono). Lidos contra o diff: D2B-M1 (`ensaio_2b` trocado por `true`), D2B-M2 (`return 1` vira `return 0` na leitura dos rótulos), D2B-M3 (`case` sem o filtro de melhoria/*) e D2B-M4 (chamada do predicado no 2b real) têm cada um um teste que deve cair. Faltam mutantes para :1413, :1416 e :1417 (A1). D2B-M4 repete o I013-M1 realinhado (mesmo `de`, `para` e teste), redundância sem efeito sobre a prova.
- Suíte inteira: no CI do PR (check-runs acima).
- Fora do plano de aceite desta etapa: o ensaio não repete a recusa do real com mais de um PR aberto, fork ou outra base (`:1390`); é a recomendação A2 do review, vira cartão, não repito aqui.

## Para reabrir
Devolve ao autor: três mutantes na spec (`:1413` `!=` para `=`, `:1416` e `:1417` com `return 1` trocado por `return 0`) e dois testes de comportamento para as falhas de `:1416` e `:1417` (os falsos `falha_lista` e `revlist_falha` já existem em `tests/test_fechar.py` e `tests/test_fechar_base_andou.py`). Na volta, `forge-check parecer delta docs/qa/v049-fechar-dryrun-2b.md` lista o que reteste.

## Rodada 2 (E1.444, só o delta 3a1483b7..cfb47498; `forge-check parecer delta` listou `tests/mutantes/v049-fechar-dryrun-2b.json` e `tests/test_fechar_rotulo_perdido.py`; `bin/forge-fechar` sem mudança no intervalo)

- ci: cfb47498602ea9ae7d2d843909f1e47a316dce10 verde
- detalhe do ci: `gh pr checks 1217` no head cfb47498: 21 pass (suíte 1 a 10 de 10, catraca, catraca (conferência), instalação, pareceres) e 5 skipping; só `bateria (espera parecer)` pendente, como esperado.

O A1 da rodada anterior está resolvido (mutantes e testes abaixo).

| Item do delta | Prova (lida, sem rodar mutante) | Resultado |
|---|---|---|
| D2B-M5 (`:1413`, `!=` vira `=`) | o `de` casa uma vez, em `bin/forge-fechar:1413`; com a troca a base andada pula o 2b e sai 0, e `test_dry_run_com_rotulo_e_base_andada_para_como_o_real` espera rc 1 | aponta a linha certa; o teste cai |
| D2B-M6 (`:1416`, lista de PRs que falha) | o `de` casa uma vez, em `:1416`; com `return 0` o ensaio sairia 0, e `test_dry_run_lista_de_prs_que_falha_para` (falha_lista=9, as 3 tentativas do `ler`) exige rc 1 e a frase "não consegui ler os PRs de melhoria/x" | aponta a linha certa; o teste cai |
| D2B-M7 (`:1417`, contagem da base que falha) | o `de` casa uma vez, em `:1417`; com `return 0` o ensaio sairia 0, e `test_dry_run_contagem_da_base_que_falha_para` (revlist_falha) exige rc 1 e a frase "não consegui contar os commits da base" | aponta a linha certa; o teste cai |
| D2B-M4 removido | duplicava o I013-M1 (mesmo `de`, `para` e teste); a spec fica com 6 mutantes (D2B-M1 a M3, M5 a M7), dentro de 3 a 16 | sem perda de cobertura |
| Sondas S1 e S2 | viraram os dois testes novos, com rc 1, frase, sem `[2b]` no stdout e sem criação nem merge | cobertas |
| S3 | cortada para o PR2 do desenho, com comentário no corpus; é a recomendação A2 do review | fora desta passada, por decisão do pedido |

Passam no head: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_fechar_rotulo_perdido` · `Ran 13 tests in 13.616s · OK`. Os mutantes não foram rodados nesta máquina (ordem do dono); os da spec rodam no CI. Vermelho antes do verde: as guardas de `:1416` e `:1417` já estão no head, sem mudança; a queda sem a guarda é a de D2B-M6 e D2B-M7, lida acima, não executada.
