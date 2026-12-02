---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: b098de10b367b98842e9449cd472adbee282c6ee
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-rotulo-nao-cancela-catraca, #1133, E14.1350)

2ª rodada (volta 1), só o delta `8a7b1fef..b098de10` lido por `forge-check parecer delta`: `.github/workflows/catraca.yml`, `changelog.d/v048-rotulo-nao-cancela-catraca.md`, `tests/mutantes/v048-rotulo-nao-cancela-catraca.json` e `tests/test_catraca_rotulo_nao_cancela.py`.

## Achados
- A6 (bloqueante) .github/workflows/catraca.yml:22 · CI não verde no b098de10 pela regra do dono de 02/12: `bateria` não aparece em `gh pr checks 1133` e `catraca` está fail (run 46858527244, cancelado pelo evento seguinte). Sem as três obrigatórias em pass, o review não aprova (R-REVIEW). O código fecha A1 a A5.

## Sondas

## Parecer
Reprovado só pelo CI (A6). No código, a volta 1 fecha os achados da 1ª rodada, e o defeito original não volta.

- A1 fechado: o grupo agora é um só por PR (`catraca-${{ github.ref }}`, linha 21). Rodadas do mesmo PR não correm mais em paralelo, então uma rodada de rótulo velha não termina depois da nova. O M4 e o M5 (grupo por `run_id` e grupo por ação) morrem.
- A2 fechado: `cancel-in-progress` fica falso só para `labeled` (linha 22). `unlabeled`, `edited`, push e os demais cancelam a rodada em andamento e a pendente, ou seja, a revogação vence. O M3, o M9 e o M10 morrem.
- A3 fechado: o teste modela a fila do GitHub (uma rodada em andamento e uma pendente, a pendente nova substitui a velha) e confere, em todas as 216 sequências de 3 eventos, que a rodada que decide é a do evento mais novo.
- A4 fechado: o comentário passou a descrever rodadas em série. O CI desta rodada confirma: o agregador da rodada cancelada (46858527244) terminou às 10:11:10, e a conferência da rodada seguinte (46858539513) começou às 10:11:13.
- A5 fechado: o comentário cita a tentativa 1 do run 46840249483, que `gh api .../attempts/1/jobs` confirma (conferência `cancelled` às 08:19:44, `catraca` `failure` às 08:19:48).
- O defeito original não volta: `labeled` não cancela mais (o M1 e o `test_labeled_nao_cancela_a_rodada_em_andamento` cobrem isso). O `labeled` fica pendente atrás da rodada do código, e o `catraca` dele sai por último.

Risco que fica, sem achado: o modelo do teste é uma réplica da semântica de concorrência do GitHub, não o GitHub. O que prova o comportamento real é o próximo PR que receber rótulo durante uma rodada. Um cancelamento por `edited`, `unlabeled` ou push ainda deixa um `catraca` vermelho, que a rodada seguinte substitui. Isso é desenho anterior a este PR e não piora com ele.

## Verificações
- Testes do diff, à mão no head b098de10: `python3 -m unittest tests.test_catraca_rotulo_nao_cancela` · Ran 11 tests, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-rotulo-nao-cancela-catraca.json` · M1 a M10 morreram (um por guarda mudada nas linhas 8, 21, 22 e 81).
- ci: b098de10b367b98842e9449cd472adbee282c6ee não verde (regra do dono de 02/12: verde só com `bateria`, `bateria (python 3.14)` e `catraca` em pass; um check que não aparece conta como não verde). `bateria (python 3.14)`: pass. `bateria`: ausente. `catraca`: fail (run 46858527244).
- `gh pr checks 1133` no b098de10: suíte 1/10 a 10/10, bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), instalação, teto de pulados, árvore já provada, catraca (conferência) e catraca (espera rótulo) em pass.
- Tamanho: 2 linhas de código mudadas no delta, dentro do H1.
