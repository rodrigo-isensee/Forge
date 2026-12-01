---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-ci-reusa-bateria
commit: 6d69ac62a7296a915057e3f46dc8cad4816caf35
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-30
---
# Review de devops: melhoria/v048-ci-reusa-bateria (PR 1072, 1ª rodada)

## Parecer
Aprovado, sem achado bloqueante. Diff lido contra a develop: `.github/workflows/ci.yml` (+16), `scripts/arvore-testada.py` e testes.
- ci: 6d69ac62a7296a915057e3f46dc8cad4816caf35 verde

O run do ci.yml no `Revisar-sha` (run 46545841657) concluiu em success; o run do head atual (4ce1f3d2) também, e o diff entre os dois é só `docs/qa/`, `docs/reviews/` e `docs/security/`. Em `gh pr checks 1072` só `bateria (espera parecer)` e `catraca (espera rótulo)` ficam pendentes, como previsto.

## Pipeline (checklist de workflow)
- Passo novo `testada` (`git rev-parse 'HEAD^{tree}'` para `$GITHUB_OUTPUT`) e passo-selo `árvore testada <árvore>`: sem `permissions` novas, sem segredo, sem ação de terceiros nova (nada a fixar por SHA).
- Entrada: a árvore é um hash git calculado no runner, não texto do PR; vai para o `run:` por `env: TESTADA`, e a única interpolação direta é o nome do passo, que só leva esse hash. Sem `pull_request_target`.
- O selo é passo de um job existente (`árvore já provada na develop`), fora do `needs` do agregador `bateria`: não muda o nome do check exigido nem cria job novo (teto de jobs). Passo sem `always()`: só fica em success se os anteriores passaram.
- Falha fechada: `arvore-testada.py` exige o job do selo em success, no mesmo run, head, tentativa e `run_id`, com exatamente um passo `árvore testada <selo>` em success; sem selo, a suíte roda inteira. A prova não afrouxa a do caminho sem selo (head do mesmo repositório, PR mesclado na develop, `merge_commit_sha`, run mais recente decide).
- `R-MAIN`: nenhum workflow escreve na `main` nem publica release. `R-VERIFY`: sem `continue-on-error`, `[skip ci]` nem teste pulado.

## Custo e rollback
`R-CUSTO`: um passo de um `echo` por run de PR, sem minuto relevante; o ganho é o push na develop reaproveitar a bateria do PR quando a árvore do merge de teste é a selada (menos 5 partes por merge). Sem artefato nem cache novo. Rollback: reverter o commit; sem selo o push na develop volta a rodar a suíte inteira. Mudança em arquivo protegido de `.github/` pode pedir o rótulo `afrouxa-regra` (aviso ao `tech-lead`); este parecer não o decide.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes do PATH desta estação (lacuna a instalar por `scripts/preparar-estacao.sh`); a validação dos workflows ficou com o job `bateria (passos)` do CI, verde.
