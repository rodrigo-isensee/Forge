---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1783, PR 1433, C2 da sonda do CI diário)

Classe C (`forge-check pr`: `.github/workflows/diario.yml` protegido pela catraca). Head do PR conferido por `gh pr view 1433 --json headRefOid`: 9bf5dc2c, sem commit depois dele.

- ci: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b verde

## Achados
- A1 (recomendado) tests/test_diario_mutantes_matriz.py:45 · o teste diz que as partes cobrem a fatia, mas só confere que são disjuntas; trocar `pos % 3` por `pos % 4` some 14 das 58 specs do dia e o teste segue verde. Sugestão: comparar a união das 3 partes com a fatia calculada sem a divisão.

## Sondas

## Parecer
Aprovado. O diff faz o que o C2 pede: o job `mutantes` vira matriz `parte: [1, 2, 3]` com `fail-fast: false`, cada parte pega as specs da fatia do dia com posição `% 3` igual à sua, e ficam o `timeout-minutes: 60`, o `exit "$ruim"` e o ciclo `i % 30`. O `cartao` agrega por `needs.mutantes.result`, que numa matriz falha se uma parte falhar: a issue continua abrindo. Código: 13 linhas no `diario.yml`, dentro do teto H1, um comportamento só.

Guardas novas do diff: `if pos % 3 != parte` (M4) e `pos += 1` (M5), as duas com teste de comportamento que executa o Python do passo de verdade, com ambiente limpo e `python -I`. As linhas `ruim=1` e `exit "$ruim"` (M6, M7) já existiam e não mudaram; o teste delas lê o texto, o que basta para uma guarda que não mudou. O conserto de `tests/test_suite_partes.py` (tirar a `PARTE` herdada da suíte do ambiente do subprocesso) está certo: sem ele, a parte da suíte no CI (1 a 10) seria lida como a parte da matriz.

A1 é lacuna do teste, não defeito do código: o código atual cobre a fatia inteira (20 + 19 + 19 = 58 specs no dia de hoje, contadas executando o passo). Vira cartão depois do merge.

Provas lidas: CI do head 9bf5dc2c verde em todos os checks concluídos (suíte 3.12 nas 10 partes, instalação 3.14, bateria e catraca de conferência), fora os que esperam parecer ou rótulo. Rodei os testes que o diff toca: `tests.test_diario_mutantes_matriz` e `tests.test_suite_partes.FiacaoDoCI` com `PARTE=2` no ambiente, 23 testes OK. Mutantes declarados: o `bin/forge-mutante` recusou por carga em todas as tentativas (rc 2, "load1/nproc 1.00 no teto 0.75", cerca de 20 min de espera); apliquei à mão as duas guardas novas, M4 (`if False:`) e M5 (`pos += 0`), e o teste delas falhou nas duas (mutante morto). M1 a M3, M6 e M7 são casamento de texto, e o autor declara os 7 mortos. A prova de pronto do autor (`forge-testes-1433.out`, rodada pelo Controlador) tem o formato da saída do `forge-testes` (3.14 rc=0; 3.12 ausente localmente); o 3.12 vale pelo CI.
