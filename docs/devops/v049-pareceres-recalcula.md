---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: d43cc36bee3680e7f5a586bdd5fa995d443c9b64
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Parecer de devops: v049, E1.2304 (PR 1501: revalidação do delta da volta E1.2290)

Gatilho: toda mudança em `.github/` (`R-REVIEW`). Escopo: só o delta `28d1f8e3..d43cc36b` em `.github/workflows/pareceres.yml` (parecer anterior reprovado: A1 bloqueante, A2 a A6 recomendados). Lido junto `tests/test_pareceres_recalcula_jq.py`.

- ci: d43cc36bee3680e7f5a586bdd5fa995d443c9b64 verde via 49312fdbf6f60c0a2d646ef40f03e9819e15d2de

## Detalhes
**A1 resolvido.** O workflow acha o PR aberto do commit do status (`commits/$SHA/pulls`, só base e head do próprio repositório) e busca o run de CI por `head.sha` desse PR; o sha do status não entra mais na busca do run. Sem PR aberto, sai sem fazer nada. O par ancestral/head tem teste em `tests/test_pareceres_recalcula.py` (13 testes, rodados por mim: OK).

**A2 resolvido.** Run do head em andamento sai com `::warning::` pedindo o rerun do job `bateria (pareceres)` à mão; sem laço de espera.

**A3 resolvido.** O comentário do `cancel-in-progress: false` diz "1 em curso e 1 pendente, e um mais novo substitui o pendente".

**A5 resolvido.** O comentário do `if` diz que o `full_name` é sempre igual no evento `status` e aponta as guardas reais de `head.repo`, `base.repo` e `head_repository`. Condição mantida, inofensiva.

**A4 resolvido pelo teste de jq real.** `tests/test_pareceres_recalcula_jq.py` roda o filtro do run (guarda de fork, fork apagado, nome parecido) e o `FILTRO_JOB` com o `jq` real; rodado por mim: 4 testes, OK. Falha em vez de pular se o `jq` faltar.

**A6 persiste.** `actionlint` e `zizmor` seguem ausentes nesta estação (`which` sem resposta): o workflow, com `actions: write`, não foi lido por eles aqui, e não finjo leitura. Quem instala é `scripts/preparar-estacao.sh`. Leitura manual do checklist de `ci-cd`: `permissions` mínimas por job (`actions: write` só no job, `contents: read` no topo), sem checkout, sem ação de terceiros, entradas do evento só por `env:`, `timeout-minutes: 3`, id do job validado como dígitos, um único `POST`; `R-MAIN`, `R-VERIFY` e `R-CONFORMIDADE` sem toque. Limite já declarado: o evento `status` só roda o arquivo da `main`, então o efeito vivo só vem depois da release.

## Provas
- `gh pr checks 1501` no head `49312fdb`: tudo verde (suíte 10/10, instalação, verificações longas, mutação das specs do diff, teto de pulados, `bateria (pareceres)`, `bateria (suíte verde, falta parecer)`, catraca da conferência); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo.
- O `49312fdb` difere do `d43cc36b` só por `docs/reviews/v049-pareceres-recalcula.md` (G3.7).
