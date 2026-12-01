---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-custo-hook-reduzir
commit: 4d2e0d41d28370c5c086be4afe3547e8395dfb62
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (CUSTO-HOOK-REDUZIR, E14.790; review E14.810, PR 1071)

1.ª rodada, sobre a develop em f5c014d93ca8cad2915dd23519ca4afa7ed57804.

## CI e verificadores
- ci: 4d2e0d41d28370c5c086be4afe3547e8395dfb62 verde
- lido em `gh pr checks 1071`: as 5 partes da suíte, instalação, python 3.14, verificações longas, passos, teto de pulados e catraca (conferência) em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo
- mutantes declarados, rodados no head 4d2e0d41 (`bin/forge-mutante`): os 6 de `tests/mutantes/v048-custo-hook-reduzir.json` morrem (hooks/conformidade.py:4204, 4211, 4240, 4242, 4243, 4245), e o da guarda de `quem` atualizado em `tests/mutantes/v0480-ordens-guarda-2.json` também morre (hooks/conformidade.py:4204)
- a medida nova do corpus (5943555) é o teto do teste do corpus; a suíte do CI verde no head a confirma, sem rerrodar

## Arquivo protegido (hooks/conformidade.py): nenhuma recusa afrouxou
- as 6 linhas mudadas trocam `all(<gerador>)` por `all(map(...))` com a mesma função (`isinstance` com `str`, `lista_de_textos`, `pacote_valido`, `entrada_valida`); o `all` curto-circuita igual, e cada `map` vem depois da guarda `isinstance(..., list|dict)` de antes, então nenhuma entrada nova chega a levantar exceção
- `tests/test_hooks.py`: nenhuma asserção de recusa ou de liberação mudou; o teste da política malformada só ganhou 4 casos de recusa (papel, ação, pacote e flags congeladas com item não texto), com mínimo de 14 casos afirmado
- a medida do corpus está no corpo do PR (antes 6099771, depois 5943555, -2,56%, subprocessos iguais em 4607) e em `tests/provas/v0479-corpus-custo.md`, com o vermelho antes do verde

## Checklist (leitura)
- escopo: faz o que a E14.790 pede (o maior trecho medido, sem mudar decisão), nem mais
- tamanho (H1): cerca de 10 linhas de código, um comportamento
- guardas do diff: uma por linha mudada, cada uma com mutante e teste do ramo de falha por subprocesso
- commit único, Conventional Commits em português; fragmento em `changelog.d/`, `CHANGELOG.md` intocado
- ordem do dono de 30/11 (não juntar antes da promoção da 0.48.4) registrada no PR; fica com quem integra

## Parecer
Aprovado. Troca equivalente e medida, sem afrouxar recusa, guardas com mutante morto e CI verde no head. O check `catraca (espera rótulo)` segue pendente até o rótulo, aplicado pelo Jarvis depois das três revisões.
