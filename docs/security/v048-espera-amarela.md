---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1041, espera amarela pela B2, E14.666)

Revalidação por delta do parecer de desenho (E14.651, commit `aab24476`, no git). Delta lido com `forge-check parecer delta`, de `aab24476` até `c1d83214`. No domínio: `.github/workflows/espera.yml` (novo), `ci.yml`, `catraca.yml`, `scripts/ci-local`, `docs/protecao-de-branch.md` e `tests/test_catraca.py`. Também li, fora do domínio, `tests/test_espera_amarela.py`, que é o teste de fixação pedido. A B2 foi aplicada com os 9 itens, e os três achados anteriores estão resolvidos.

## Gatilhos
Gatilhos: permissões de workflow do CI, token de escrita, portão de merge (checks exigidos `bateria` e `catraca`).

## Achados

## Sondas

## Detalhe dos achados

### Achados anteriores
- **A1 (bloqueante): resolvido.** O job saiu do `ci.yml` (diff `ci.yml:744-775` removido, e o `outputs.espera` do agregador também). `grep write` no `ci.yml` e no `catraca.yml` só acha o comentário `ci.yml:34`. As guardas de origem seguem intactas e a suíte do head passou (partes 1 a 5 verdes).
- **A2 (recomendado): resolvido.** O job saiu do `catraca.yml`. A guarda sem escrita foi estendida ao `catraca.yml` em `tests/test_espera_amarela.py:170-173`.
- **A3 (recomendado): resolvido.** `espera.yml:26` exige o head no próprio repositório e exclui o Dependabot. A fixação está em `tests/test_espera_amarela.py:159-161`.

### Os 9 itens da fixação contra o head
1. Uma escrita só, `statuses: write`, no job (`espera.yml:33-35`). O nível do workflow fica em `contents: read` (`:19-20`). O `actions: read` é leitura e serve à consulta dos runs. Teste: `test_1` (a regex também pega `write-all`).
2. Nenhum `uses:`, checkout, artefato nem `pull_request_target`. Teste: `test_2`.
3. Nenhum `${{` dentro do `run:`. A entrada chega só por env (`:38-42`), e os filtros do jq leem `env.FLUXO` e `env.CONTEXTO`, sem interpolar texto. Teste: `test_3`.
4. O contexto é só um dos dois literais (`:46-47`), e o POST único usa `$CONTEXTO` (`:77`). Teste: `test_4`. Os statuses do head medidos são só `bateria (espera parecer)` e `catraca (espera rótulo)`, ambos `pending`, de `github-actions[bot]`, e nenhum com o contexto exato.
5. O estado é só `pending` ou `success`. Teste: `test_5`.
6. O sha alvo é só `github.event.pull_request.head.sha`. Teste: `test_6`.
7. A guarda de repositório é `:26`. Teste: `test_7`.
8. Não há `continue-on-error`. O `timeout-minutes: 45` fica acima do teto de 40 min do laço (`:50`). Teste: `test_8`.
9. O `ci.yml` e o `catraca.yml` não têm escrita, e os nomes `CI` e `Catraca` batem com o filtro da consulta. Teste: `test_9`.

### Riscos residuais (sem achado, por proporcionalidade)
- **Run de mesmo `head_sha` vindo de outro PR, inclusive de fork.** A consulta `:52` filtra por `head_sha` e `event=pull_request`, mas não pelo número do PR. Um fork que abra PR com o mesmo commit pode fazer o último run `CI` ser o dele. O máximo que ganha é amarelar ou esverdear um contexto de espera, que não é exigido. O check exigido de nome exato nunca é gravado. Fica como informativo.
- **Token de escrita vivo durante o polling.** Medido: até 17 min no head. Isso já estava aceito na B2 do desenho, e o escopo é só `statuses`.
- **PR que edita o próprio `espera.yml`.** O `pull_request` roda a versão do PR, o mesmo risco de qualquer workflow. O que barra é a fixação, o review e o fato de que o token do bot não tem o escopo `workflow`, então só o dono envia mudança em workflow.
- **Falha da API.** O job sai vermelho por falha fechada (`:52`, `:55`, `:64`). É o check `espera em andamento (...)`, não o sinal de espera. Para o `tech-lead`, fora do meu domínio: conferir se isso atende o "nunca vermelha" da ordem. O limite do check run verde ao lado do status amarelo está documentado em `docs/protecao-de-branch.md:31`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o diff, `forge-check parecer delta`, `python3 -m unittest tests.test_espera_amarela` (15 testes OK), `gh pr checks 1041` e `gh api` de leitura dos runs e dos statuses do head. `zizmor`, `actionlint` e `gitleaks` não estão no PATH (lacuna) e não instalei nada.
- ci: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c verde
