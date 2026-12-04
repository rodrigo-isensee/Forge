---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 9cfda302a9e4597bea6597182d3aef707268d9de
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049 (E1.36, PR 1160, corte C2 do G2)

- ci: 9cfda302a9e4597bea6597182d3aef707268d9de verde
- suíte: 9cfda302a9e4597bea6597182d3aef707268d9de rc=0 módulos=test_forge_vigia,test_ci_workflow

Diff testado: `88c4886e..cf9d92f7` (3 arquivos: `.github/workflows/catraca.yml`, `tests/test_ci_workflow.py`, `changelog.d/v049-g2-c2-catraca.md`). CI do head lido por `gh api .../commits/cf9d92f7/check-runs`: todos `success` (suíte 1 a 10 de 10, teto de pulados, bateria 3.14, verificações longas, passos, pareceres, instalação 3.14, árvore já provada, conferência da catraca); `skipped` só os jobs de push na develop e a cobertura informativa. "bateria (espera parecer)" e "catraca (espera rótulo)" também `success` neste head.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Catraca roda quando o PR sai do rascunho (P5, C2) | `test_p5_catraca_roda_no_ready_for_review` | `ready_for_review` na lista `types` de `catraca.yml` | passa; falha na base (prova) |
| O CI pesado não roda nesse evento | `test_p5_ci_nao_roda_no_ready_for_review` | `ci.yml` sem `ready_for_review` | passa; mutante em `ci.yml` morre |

Rodada local: `python3 -m unittest tests.test_ci_workflow.CatracaNoReadyForReview -v` no commit `cf9d92f7`: 2 testes, OK.

## Vermelho antes do verde
`bin/forge-testes --vermelho 88c4886e436d5ebdf4eb5b4a17de0d6883e0effb --modulos test_ci_workflow`:

```
tests.test_ci_workflow.CatracaNoReadyForReview.test_p5_catraca_roda_no_ready_for_review · H=ok · B=falha · prova (asserção)
tests.test_ci_workflow.CatracaNoReadyForReview.test_p5_ci_nao_roda_no_ready_for_review · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=12; prova (asserção)=1
```

O segundo teste é guarda negativa (o `ci.yml` da base já está certo), por isso passa na base. A prova dele é o mutante: numa cópia descartável, `ready_for_review` somado a `types` do `ci.yml` derrubou o teste (`'ready_for_review' unexpectedly found in [...]`, FAILED failures=1).

## Bordas
- `tipos()` lê só a linha `types:` logo após `pull_request:`; se o formato do YAML mudar (lista em várias linhas), o teste quebra com erro em vez de passar vazio: falha segura.
- Sem código de `bin/`, `hooks/` ou `tests/catraca.py` no diff, sem condição Python mudada: o forge-mutante de spec não se aplica; a mudança é um valor de lista YAML, coberta pelo mutante manual acima.
- Segurança e review no mesmo head aprovados; este parecer não os reabre.

## Revalidação no head 47fe547d (E1.54, delta da volta E1.52)
Delta: `47fe547d` altera só `tests/test_forge_vigia.py` (+16 linhas): `test_c1_nenhum_workflow_reage_...` passa a pular `ready_for_review` só quando o arquivo é `catraca.yml`, e o teste novo `test_c1_excecao_ready_for_review_so_na_catraca_leve` guarda a exceção. CI do head: run 47235479647 `success`, todos os check-runs `success` ou `skipped` (suíte 1 a 10 de 10 inclusa); o descendente `1d78d574` difere só em `docs/security/`.

Rodada local (carga 1,5 a 1,9): `python3 -m unittest tests.test_forge_vigia.Custo tests.test_ci_workflow`: 23 testes, OK.

Mutantes à mão em cópia descartável (`git checkout -- .github` entre eles; árvore limpa no fim), rodando `tests.test_forge_vigia.Custo`:

| Mutante | Esperado | Resultado |
|---|---|---|
| `ready_for_review` somado a `types` de `ci.yml` | C1 barra fora da catraca | morreu (failures=1) |
| `converted_to_draft` somado a `types` de `catraca.yml` | C1 barra em todo workflow | morreu (failures=1) |
| terceiro job em `catraca.yml` | exceção só para os dois jobs leves | morreu (failures=1) |
| `timeout-minutes: 30` num job da catraca | teto de tempo da exceção | morreu (failures=1) |
| `ready_for_review` em `espera.yml` (`workflow_run`, sem `pull_request:`) | n/a | sobreviveu; equivalente: o C1 só lê blocos `pull_request:`, e `workflow_run` não reage a esse evento |

Conclusão: a exceção é estreita; o resto do C1 segue barrando. Sem bug novo.

## Revalidação no head 1f689684 (E1.62, delta da volta 2 / E1.60)
Delta (forge-check parecer delta): `tests/test_forge_vigia.py` (asserção de `strategy:` vazio nos jobs da catraca; docstring alinhada à soma de 15 min) e `tests/mutantes/v049-g2-c2-catraca.json` (M1: matriz no job `conferencia`; M2: matriz no job `catraca`). O descendente `e3a0d540` difere só em `docs/security/`.

CI do head `1f689684`: check-runs lidos por `gh api .../check-runs`, todos `success` ou `skipped` (suíte 1 a 10 de 10, teto de pulados, bateria 3.14, verificações longas, passos, pareceres, instalação 3.14, conferência da catraca).

Rodada local (carga baixa, um por vez): `python3 -m unittest tests.test_forge_vigia tests.test_ci_workflow`: 48 testes, OK.

`bin/forge-mutante tests/mutantes/v049-g2-c2-catraca.json` (teste que deve cair: `test_c1_excecao_ready_for_review_so_na_catraca_leve`):

    forge-mutante: pedido=v049-g2-c2-catraca rev=1f689684b983 spec=7560e74827610b10591db1c3a0f4e39294dbf519c6f082762bc1e2bb9c89d643
    M1 · morreu · .github/workflows/catraca.yml:34
    M2 · morreu · .github/workflows/catraca.yml:100

Os dois mutantes morrem; sem sobrevivente. Sem bug novo.

## Revalidação no head 9cfda302 (E1.73, delta da volta 3 / E1.66)
Delta (forge-check parecer delta, `1f689684..2ca602f3`; o descendente `2ca602f3` difere só no parecer de segurança): `tests/test_forge_vigia.py` (a asserção de `strategy:` vira `assertNotIn` de `strategy` e de `matrix` no texto dos jobs, em qualquer grafia) e `tests/mutantes/v049-g2-c2-catraca.json` (M3: chave `"strategy":` entre aspas no job `conferencia`).

CI do head `9cfda302`: check-runs lidos por `gh api .../commits/9cfda302/check-runs` (26): todos `success` ou `skipped` (skipped só os jobs de push na develop e a cobertura informativa). Rodada local (carga 7,8): `python3 -m unittest tests.test_forge_vigia.Custo`: 10 testes, OK.

`bin/forge-mutante tests/mutantes/v049-g2-c2-catraca.json` no checkout de `9cfda302`:

    forge-mutante: pedido=v049-g2-c2-catraca rev=9cfda302a9e4 spec=15262c4f9813659956067622c140f7a14a4b253ba00eb98ed90c7b9b77813afa
    M1 · morreu · .github/workflows/catraca.yml:34
    M2 · morreu · .github/workflows/catraca.yml:100
    M3 · morreu · .github/workflows/catraca.yml:34

Cobertura do delta: `bin/forge-mutante --cobertura --base 1f689684b983c72da5dc4cd6ce72985dbf150982` só diz `spec editada` (M3 somado), sem linha sem mutante. Contra a base inteira (`--base 3ae861b5`) lista `não coberto: .github/workflows/catraca.yml`: é a linha `types: [..., ready_for_review]` da volta 1, valor de lista YAML (não condição Python), guardada por `test_p5_catraca_roda_no_ready_for_review` (vermelho na base, provado no parecer da 1.ª rodada) e fora do delta desta volta; sem alteração desde então.

Conclusão: M1 a M3 morrem, sem sobrevivente e sem bug novo.
