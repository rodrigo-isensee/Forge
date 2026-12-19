---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-verde
commit: 0db9e675d27e723499e352cd03266b41075fcb3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2851, PR 1593, primeira rodada)

Classe C (`.github/workflows/diario.yml`, protegido pela catraca). Diff inteiro contra a develop (base 573b5309, 3 commits, 7 arquivos). Head do PR conferido por `gh pr view 1593 --json headRefOid`: 0db9e675.

- ci: 0db9e675d27e723499e352cd03266b41075fcb3c verde
(run 50380565090, evento pull_request, headSha 0db9e675: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo; os dois jobs `mutação (specs do diff)` verdes para as duas specs mexidas.)

- afrouxamento real: não
(Os tetos de 60 min por job e de 900 s por spec ficam; a recusa de `PARTE` fora do conjunto segue saindo com 1, só ampliada ao 4 que a matriz passa a ter; nenhuma spec sai da fatia.)

## Achados
- A1 (recomendado) tests/test_diario_mutantes_matriz.py:17 · A docstring da classe ainda diz "matriz de 3 partes"; o comentário da linha 16 explica o nome mantido, mas a docstring pode dizer 4 sem mudar nome nenhum. Cartão depois do merge.

## Parecer
Aprovado. O comportamento é um só: a fatia do dia passa de 3 partes por índice a 4 partes equilibradas por peso (nº de mutantes da spec, maior primeiro, sempre na parte menos carregada, empate pelo nome). São cerca de 28 linhas de código no `diario.yml`, dentro do teto H1. A ordem é determinística (ordenação por peso e nome; saída ordenada pelo nome), então as 4 partes calculam a mesma distribuição sem conversar.

Medida própria na árvore do head (1892 specs, os 30 dias do ciclo, só contagem de mutantes): a parte mais carregada cai de 176 para 118 mutantes no pior dia e, em média, de 153,7 para 106,1. O peso é proxy do tempo (a duração real depende dos testes de cada mutante); o PR traz "Como medir" (os 4 jobs abaixo de 60 min no diário da develop) e critério de reversão (parte acima de 45 min ou duração total 20% maior), o que basta para essa aposta.

Guardas do diff, uma por mutante: `if leve == parte` (spec `v049-diario-mutantes-matriz.json`, a parte pega só a sua carga), a soma do peso, a ordem decrescente, a escolha da menos carregada, o conjunto de `PARTE` (recusa, teto do conjunto e saída 1) e o `if filtrada` do `--ids` (spec `v0481-f6-ci-uma-vez.json`). Os mutantes da soma, da ordem e da escolha são mortos pelo teste novo `test_pesos_desiguais_nao_juntam_as_specs_pesadas_numa_parte` (8 specs de 40, 20, 20, 20, 10, 10, 10 e 10 resultam nas cargas ótimas 30, 30, 40, 40; conferi à mão que a ordem crescente dá 50 e que o máximo põe tudo na parte 1). Se a constante `[0] * 4` divergir da matriz, o teste da união dos 30 dias acusa a spec sem parte. O CI rodou as duas specs no diff, verdes; não refiz a mutação.

Testes que o diff toca, rodados nesta cópia: `tests.test_diario_mutantes_matriz`, `tests.test_diario_mutantes_prazo` e `tests.test_suite_partes.FiacaoDoCI`, 33 testes, OK. Os nomes antigos citados em `docs/qa/v049-diario-mutantes-matriz.md` e `docs/reviews/v049-diario-mutantes-matriz.md` são registro histórico; não precisam mudar. Fragmento `changelog.d/v049-ci-diario-verde.md` presente. Os commits seguem Conventional Commits em português, cada um coerente.
