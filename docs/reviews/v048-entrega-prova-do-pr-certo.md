---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 5c1bbefe471e288e22209167c90f116ace5bd35b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (#1063, entrega confere que a prova é do PR certo, E14.728, 1ª rodada, E14.770)

Primeira rodada completa no head 5c1bbefe, diff `c7616aea..5c1bbefe`: 5 commits e 5 arquivos (`bin/forge-check` +58 -10, `tests/test_meta85_entrega.py` +68, as specs `tests/mutantes/v048-entrega-prova-do-pr-certo.json` (nova) e `v0479-meta85-forge-check.json` (M4), e o fragmento do changelog).

## Conferido
- Escopo (E14.728): o caso do PR 1051 fica coberto na 1.ª entrega. Um log de mutação de outro pedido, ou de outro rev, com `head=` colado agora reprova, e o pronto sem teste rodado também (`test_mutacao_de_outro_pedido_com_head_colado_reprova`, `test_pronto_que_diz_suite_nao_roda_reprova`). O formato que se confere é o que o `bin/forge-mutante:1042` imprime (`pedido=<spec[0]> rev=<sha[:12]>`).
- M4 da `v0479-meta85-forge-check.json`: a mudança só acompanha a nova assinatura de `motivo_da_prova`. O teste e a guarda são os mesmos, e o motivo está no commit 71890b7a e no PR. Justificado.
- Guardas: 8 linhas e 8 mutantes declarados (EP-M1 a EP-M8), cada um com teste do ramo de falha. Rodei `bin/forge-mutante tests/mutantes/v048-entrega-prova-do-pr-certo.json` no head 5c1bbefe e os 8 morreram. Testes do item: `test_meta85_entrega`, Ran 22 tests, OK.
- Tamanho (H1): cerca de 50 linhas de código, um comportamento. Commits em Conventional Commits, em português e com a etapa. O fragmento bate com a branch.
- `bin/forge-check` é protegido: o rótulo `afrouxa-regra` fica com o dono depois das três revisões (R-CONFORMIDADE). A mudança só aperta.
- ci: 5c1bbefe471e288e22209167c90f116ace5bd35b verde

## Achados
- A1 (bloqueante) bin/forge-check:3755 · Na volta, `pedidos_das_specs` lê o escopo cortado pelo `--desde`: a spec commitada antes da conferida some e o log legítimo do forge-mutante reprova como "de outro pedido" (S1). O PQ de volta (5094) junta `--desde` e `--mutantes`. Ler as specs de base-sha..head.
- A2 (recomendado) stacks/python/pronto.md:36 · A "Prova da entrega" das stacks (python:36, node-react:38) ainda descreve só `head=` e `rc=0`. Falta dizer que o pronto precisa mostrar testes rodados e que a mutação precisa da linha `forge-mutante: pedido= rev=` quando há spec no diff, para o projeto saber o que a entrega passou a cobrar.

## Sondas
- S1 · arnês de test_meta85_entrega: spec p-certo e código em c1 (conferida), depois só código; `entrega --desde c1 --mutantes` com `forge-mutante: pedido=p-certo rev=<head12>` · espera: rc=0 · obtido: rc=1, "a linha do forge-mutante é de outro pedido (pedido=p-certo, fora das specs do diff)"

## Parecer
Reprovado por A1. A conferência nova funciona na 1.ª entrega, mas quebra na volta, que é justamente quando o PQ do autor sai com `--desde` (`bin/forge-check:5094`). Na volta, o autor que roda a mutação de verdade é barrado. O parecer de segurança (A1 dele) chegou ao mesmo defeito por outro caminho: apagar a linha do log passa a valer. Correção sugerida: em `linhas_de_entrega`, chamar `pedidos_das_specs` com os arquivos de `base_sha..head` (a branch inteira) e não com o delta, e incluir um teste com `--desde` nos dois sentidos: o log certo passa e o log sem a linha reprova. A2 vira cartão depois do merge.
