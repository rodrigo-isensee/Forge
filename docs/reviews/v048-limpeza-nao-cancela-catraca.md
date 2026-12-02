---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: fa1ee3f3f35601a002e8497da1a566381fca6933
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 · LIMPEZA-CANCELA-CATRACA (E14.1444, PR #1141, volta do A2 da segurança)

3ª rodada, só o delta lido por `forge-check parecer delta` (intervalo `9c17959d..18763cc4`, revalida: sim): no domínio, `.github/workflows/catraca.yml` (+5/-1), `tests/test_catraca_limpeza_nao_cancela.py` (1 teste) e `tests/mutantes/v048-limpeza-nao-cancela-catraca.json` (M6 a M8), todos do commit `fa1ee3f3`; o `18763cc4` só toca `docs/devops/`. Dentro do teto H1.

## Achados
- A1 (recomendado) tests/test_catraca_limpeza_nao_cancela.py:51 · O teste novo confere o texto do filtro, não o comportamento: um jq certo com outra grafia (`$ENV.HEAD_REF`) o reprova, e um erro de semântica com o mesmo texto passa. Vale em cartão um teste que rode o filtro sobre runs de fixture.

## Parecer
**Aprovado.**

- **A2 da segurança (parecer 6e27d322) resolvido.** O `select` em `catraca.yml:88` agora exige também `.event == "pull_request"`, `.head_branch == env.HEAD_REF` e `.head_repository.full_name == env.HEAD_REPO`: a run de outro PR no mesmo sha (fork de terceiro) não conta mais como mais nova. O workflow só dispara em `pull_request` (linha 7), então o filtro de evento não descarta rodada legítima.
- **Entrada não confiável:** `head.ref` e `head.repo.full_name` entram só por `env:` (linhas 85 e 86) e são lidos no jq por `env.*`, sem interpolação no shell nem no programa jq; no texto do filtro o shell expande só `$HEAD_SHA` e `$RUN_ID`, que vêm do contexto do GitHub. O `gh --jq` (gojq) aceita `env`.
- **Resto conhecido, aceitável:** dois PRs do mesmo ramo e repositório para bases diferentes ainda se enxergam; é o mesmo autor, sem caminho de terceiro.
- **Mutantes:** `bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json --processos 1` (rev fa1ee3f3): M1 a M8 `morreu`; M6, M7 e M8 em `catraca.yml:88`, um por conjunção nova. Testes do item: `python3 -m unittest tests.test_catraca_limpeza_nao_cancela`: 8 testes, OK. Os testes leem o YAML, como nas rodadas anteriores (A1).
- **A1 da rodada anterior** (ramo de falha fechada sem mutante) segue como cartão, fora deste delta.
- **CI:** sem linha `ci:`. `gh pr checks 1141` responde `no checks reported` e `gh run list --branch` não tem run para `fa1ee3f3` nem para o descendente `18763cc4` (o último run é do `6e27d322`, verde). A aprovação é do conteúdo; o merge espera o CI verde no head.
- **Commit:** `fix(catraca): rodada mais nova filtra também por evento, ramo e repositório de origem (...)`, Conventional Commits, um comportamento.
