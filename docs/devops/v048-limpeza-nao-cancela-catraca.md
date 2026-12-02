---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 9c17959d43ce4bfa5db024a30d73a093f1d45fa0
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: Catraca sem cancelamento por concorrência, delta 7731ecc2..9c17959d (E14.1434)

## Veredito
Aprovado. Sem bloqueante. Só o delta desde o parecer anterior (E14.1400, commit 7731ecc2).

## O que foi conferido
- Novo passo em `.github/workflows/catraca.yml:76-85` (E14.1401): lista as rodadas do `catraca.yml` no mesmo `head_sha` e sai vermelho se houver `id` maior que o da rodada atual; a rodada mais nova decide, e o verde velho não vale enquanto a nova ainda não tem job. Falha da API sai vermelha (falha fechada), como o passo de espera já fazia.
- Segurança do passo: o job `conferencia` já tem `actions: read` (linha 31), sem permissão nova. Entradas por `env:` (`HEAD_SHA`, `RUN_ID`, token), nenhuma interpolação de `${{ }}` dentro do `run:` (item 3 do checklist). Sem `continue-on-error`, sem check desligado (`R-VERIFY`), sem custo (`R-CUSTO`), sem escrita na `main` (`R-MAIN`). O agregador `catraca` ficou intacto.
- Borda considerada: a pendente descartada pela fila também tem `id` maior e deixa a rodada em andamento vermelha; é o desenho (a mais nova decide e o check `catraca` do head passa a ser o dela). Rerun de rodada antiga fica vermelho com rodada mais nova: correto.
- A1 do parecer anterior resolvido: o docstring de `tests/test_catraca_rotulo_nao_cancela.py` descreve o modelo em série. A2 resolvido: a spec obsoleta `v048-rotulo-nao-cancela-catraca.json` foi retirada.
- `python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela`: 18 testes, OK.
- CI: o GitHub Actions está em queda parcial e o head não tem checks (`gh pr checks 1141`: "no checks reported"). Parecer gravado sem a linha `ci:`; a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação, não rodados (achado de estação; quem instala é `scripts/preparar-estacao.sh`).
- Aviso ao `tech-lead`: o PR mexe em arquivo protegido de `.github/`; confira se pede o rótulo `afrouxa-regra`. A mudança não afrouxa a regra.
