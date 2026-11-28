---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 113d6e7903145af2651ef9d5f9f7106ca554a73f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · espera amarela da bateria (pareceres), volta 2 (E14.44, E14.2)

Revalidação do PR #971 (rascunho) no head 113d6e79. A volta 1 (head 35ea8912) reprovou com A1 (specs M26/M27/M1 fora da fonte, parte 4/5 vermelha) e A2 recomendado (2.ª metade da condição de tests/catraca.py:2138 sem teste).

## Delta lido
`forge-check parecer delta docs/reviews/v048-bateria-pareceres-amarela.md`: intervalo 35ea8912..113d6e79, com `revalida: sim`. No domínio estão `tests/mutantes/v048-bateria-pareceres-amarela.json` (M9), `tests/mutantes/v0481-espera-amarela-5.json` (M26, M27), `tests/mutantes/v0481-espera-amarela.json` (M1) e `tests/test_catraca.py` (2 testes). Fora do domínio: os pareceres de QA, segurança e review da volta 1. O delta não muda `tests/catraca.py`.

## Conferência dos achados da volta 1
- A1 (volta 1): resolvido. O `de` de M26 e M27 agora é o retorno com `so_velhos(nao_aprovam, velhos)` (:2164, :2172). O de M1 é `linha_de_espera(l, caminhos, velhos)` (:2177). Os três morrem e `ConferirTodas` fica verde. No CI do head, a parte 4/5 passou.
- A2 (volta 1): resolvido. `test_reprovado_com_base_trazida_e_comparacao_que_falha_nao_e_espera` traz a base por merge e força `arquivos_divergentes` a devolver None, o que dá o motivo `desatualizado: não comparei` (bin/forge-check:958). O teste afirma que a comparação foi tentada e que não houve espera. M9 tira a 2.ª metade da condição e morre pela asserção (`AssertionError: True is not false`), não por erro. O `forge_check()` carrega um módulo novo a cada chamada, então a troca de `arquivos_divergentes` não vaza para outros testes.
- S1 da volta 1 virou teste de regressão: `test_reprovado_de_commit_so_de_parecer_com_sha40_sai_1`.

## O que foi rodado
- `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho`: 28 testes, OK.
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas`: 5 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` (rev 113d6e790314): M1, M2, M3, M5, M6, M7, M8 e M9 morreram.
- `bin/forge-mutante` nas specs antigas: M26 (:2164), M27 (:2172) e M1 de v0481-espera-amarela.json (:2177) morreram.
- M9 aplicado à mão na cópia, com o teste novo rodado sozinho: falha por asserção. A fonte foi restaurada depois.

## Achados
- A1 (recomendado) tests/test_catraca.py:21 · `import unittest.mock` repete o `from unittest import mock` de :23. O teste novo usa `unittest.mock.patch.object` e o resto do arquivo usa `mock.patch`. Basta usar `mock.patch.object` e tirar a importação.

## CI
- ci: 113d6e7903145af2651ef9d5f9f7106ca554a73f verde

Run 46179650605: as partes 1/5 a 5/5 da suíte, `bateria (python 3.14)`, os passos, as verificações longas, a instalação e a árvore provada estão verdes. `bateria (pareceres)`, `bateria`, `catraca` e `catraca (conferência)` esperam o parecer ou o rótulo.

## Parecer
Aprovado. Os dois achados da volta 1 caíram. M9 prova que o ramo `não comparei` segue como defeito, e o CI do head está verde fora dos checks que esperam parecer ou rótulo. O A1 recomendado vira cartão depois do merge.

O delta tem só testes e specs, sem código de produção, e fica dentro do H1. O commit segue Conventional Commits em português.
