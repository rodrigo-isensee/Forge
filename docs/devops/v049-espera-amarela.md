---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Review de devops: v049-espera-amarela (PR 1166, E1.95), nome próprio do agregador em espera

## Detalhes
- ci: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a verde

Escopo lido: diff `8c39a5ea...7feffe03` de `.github/workflows/ci.yml`, `catraca.yml` e `espera.yml`, de `docs/protecao-de-branch.md` e do fragmento do changelog. Sem `permissions` novas (`espera.yml` segue com `actions: read` e `statuses: write`, job só, sem checkout), sem ação nova, sem custo (`R-CUSTO`), sem escrita na `main` (`R-MAIN`), sem `continue-on-error` nem pulo de teste (`R-VERIFY`).

- Os sufixos de `ci.yml` (`bateria (suíte verde, falta parecer)`) e `catraca.yml` (`catraca (conferência verde, falta rótulo)`) casam com o `job=` do `case` de `espera.yml`; o gatilho do `pending` passa a ser o nome do job, e o contexto do status continua `bateria (espera parecer)` e `catraca (espera rótulo)`. Nomes distintos: acaba o par pendente e verde com o mesmo nome.
- O check exigido não muda: sem a saída `espera`, o agregador segue `bateria` e `catraca`; `bateria (python 3.14)` intacto. A espera continua amarela e barrando, nunca verde.
- Os valores gravados em `GITHUB_OUTPUT` e o `job=` são literais; nenhuma entrada não confiável interpolada em `run:`.
- Janela de transição (`espera.yml` só vale da `main`): entre a `develop` e a release o da `main` procura o nome antigo e não acha, então o amarelo some, mas o check exigido segue ausente e barrando. Documentado em `docs/protecao-de-branch.md`; sem risco de merge indevido.
- Testes lidos e rodados à mão (só os do item): `tests/test_espera_amarela.py` 17 OK e `tests/test_ci_workflow.py` 17 OK. Mutante `v049-espera-amarela.json` não rodado: o CI do head cobre a suíte e o pedido era trabalho leve.
- Ferramentas de portão: `actionlint` e `zizmor` ausentes nesta máquina (só `shellcheck`); a validade da sintaxe vale pelo CI do head verde. Instalação é de `scripts/preparar-estacao.sh`.
- Mudança em arquivo protegido de `.github/`: o `tech-lead` confere se o PR pede o rótulo `afrouxa-regra`; os nomes dos checks exigidos não mudam. O token do bot não tem o escopo `workflow`: o envio do `.github/` é do dono.

## Achados
- A1 (recomendado) .github/workflows/espera.yml:56 · `job=` repete o nome do job de `ci.yml` e `catraca.yml`, um terceiro lugar a manter; o teste novo de `test_ci_workflow.py` prende a igualdade, então só vira cartão depois do merge se o nome mudar de novo.
