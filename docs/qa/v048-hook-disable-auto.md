---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hook-disable-auto
commit: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 HOOK-DISABLE-AUTO (E13.2, E13.35), volta 1, delta 897d2036..4479c2e3

- ci: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a verde

Delta lido: merge da develop (4222d7ee, sem conflito) e o commit 4479c2e3. Os checks do head estão verdes (suíte python 3.12 partes 1 a 5, teto de pulados, bateria passos, python 3.14 e verificações longas, instalação, árvore já provada); `bateria`, `bateria (pareceres)`, `catraca` e `catraca (conferência)` esperam parecer ou rótulo e ficam fora.

## Revalidação do achado da rodada anterior
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: o mapa conhece o módulo novo (FORGE_CHECK e REAPROVEITAM_O_LOTE) | MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check, CaminhoFiltroEAviso.test_test_hooks_pelo_caminho_roda_quem_reaproveita_o_lote_dele | módulo fora da lista | passou (local: tests.test_hooks_desarma_auto e tests.test_testes_tocados, 204 testes OK, 1 pulado herdado; CI verde) |
| A2: opção entre `pr` e `merge` entra na leitura do desarme | test_forma_duvidosa_segue_como_merge (fixture nova `-admin-antes-do-merge-bloqueia`, 8 fixtures -bloqueia) | `--admin=true` antes do `merge` | passou; M9 morreu pela asserção |
| desarme por número ou sem parecer passa | test_desarme_passa_sem_parecer | n/a | passou |

## Mutantes (bin/forge-mutante, specs v048-hook-disable-auto.json e -2.json)
    forge-mutante: pedido=v048-hook-disable-auto rev=4479c2e3b78e
    M1 morreu hooks/parecer.py:494 · M8 morreu :494 · M2, M3, M4 morreram :359 · M5 morreu :361 · M6, M7 morreram :362 · M9 morreu :494
M1 a M9 mortos, nenhum sobrevivente; a única linha de guarda nova do delta (`desarma_o_auto(toks[i + 1:j] + args)`) tem o M9. Vermelho da fixture nova: o M9 (volta a `desarma_o_auto(args)`) a derruba; as fixtures -bloqueia passam na base por natureza (guardam o portão) e quem as prova são os mutantes.

## Sondagem pelo `analisar`
`-R o/r` e `--repo=o/r` entre `pr` e `merge` com `--disable-auto`: desarme (não é merge). `-R --disable-auto merge 5` (o valor de -R) e `-sb merge 5 --disable-auto`: seguem como merge. `--admin`, `--auto` ou `--admin=false` soltos entre `pr` e `merge` não chegam a ser lidos como merge (`gh pr` não tem essas opções; o gh recusa a linha). Nada afrouxou além do declarado.

A catraca em hooks/parecer.py (protegido) espera o rótulo do Jarvis; não é achado.
