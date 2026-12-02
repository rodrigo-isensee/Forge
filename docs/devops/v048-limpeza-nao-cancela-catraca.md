---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: fa1ee3f3f35601a002e8497da1a566381fca6933
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: Catraca sem cancelamento por concorrência, delta 9c17959d..fa1ee3f3 (E14.1443)

## Veredito
Aprovado. Sem bloqueante. Só o commit fa1ee3f3, que fecha o A2 da segurança (parecer 6e27d322); o parecer anterior (9c17959d) segue valendo para o resto.

## O que foi conferido
- `.github/workflows/catraca.yml:80-90`: a busca da rodada mais nova passa a exigir também `.event == "pull_request"`, `.head_branch == env.HEAD_REF` e `.head_repository.full_name == env.HEAD_REPO`. Run de outro PR no mesmo sha (fork) deixa de reprovar este.
- Segurança (checklist 3): ramo e repositório entram por `env:` e são lidos no jq por `env.`, sem `${{ }}` dentro do `run:`. Sem permissão nova (`actions: read` já existia), sem `continue-on-error`, sem check desligado (`R-VERIFY`), sem custo (`R-CUSTO`), sem escrita na `main` (`R-MAIN`). Falha da API segue vermelha (falha fechada).
- Testes: `python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela`: 19 testes, OK (inclui `test_rodada_mais_nova_so_conta_a_do_mesmo_pr`); mutantes do filtro (evento, ramo, repositório) declarados em `tests/mutantes/v048-limpeza-nao-cancela-catraca.json`, não rodados à mão.
- CI: o head não tem checks (`gh pr checks 1141`: "no checks reported"). Parecer gravado sem a linha `ci:`; não afirma CI verde.
- Ferramentas: `actionlint`, `zizmor` e `jq` ausentes nesta estação, não rodados (achado de estação; quem instala é `scripts/preparar-estacao.sh`).
- Aviso ao `tech-lead`: arquivo protegido de `.github/` mudou; o rótulo `afrouxa-regra` vale conforme a catraca. A mudança restringe o filtro, não afrouxa regra.
