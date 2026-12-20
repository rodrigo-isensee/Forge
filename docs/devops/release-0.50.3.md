---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 1fb0dbb527740ccac1ffe22fe1202374664fbed6
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-19
---
# Review de devops: release-0.50.3

- ci: 1fb0dbb527740ccac1ffe22fe1202374664fbed6 verde

## Achados

- A1 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` ausentes nesta estação (só `shellcheck`); os dois workflows alterados foram lidos à mão, sem a varredura estática. Quem instala é `scripts/preparar-estacao.sh`.

## Detalhes
Leva: `origin/main..origin/develop` no commit da marca. No domínio de devops mudam só `.github/workflows/ci.yml` e `.github/workflows/diario.yml` (nenhum `Dockerfile*`, `compose*`, IaC nem `dependabot.yml`), mais `scripts/jarvis-forge` (shellcheck -S warning limpo), `scripts/arvore-testada.py` e `scripts/pesos-do-ci.py`.

- `ci.yml` (PR 1583): novo passo `modo` no job da árvore, com a saída `modo` validada por `case` (fora de inteira|afetados sai 1); o selo só sai com `modo == inteira`; o `--do-pr` exige o nome novo. Sem `permissions`, `uses`, segredo, `pull_request_target` ou `continue-on-error` novos; entrada não confiável não é interpolada em `run:`. Falha fechada: selo ausente só desliga o reaproveitamento. Sem custo novo (`R-CUSTO`).
- `diario.yml`: matriz de mutantes de 3 para 4 partes, fatia por peso, `PARTE` validada de 1 a 4, `fail-fast: false` e `timeout-minutes: 60` mantidos. Roda por agendamento na develop, não é check de PR; nenhum check exigido cita "parte K/3". Custo: mais um job por dia, a mesma fatia (R-CUSTO). Nada escreve na `main` (R-MAIN).
- Ações seguem fixadas por SHA; nenhuma nova.

## Delta desde o parecer anterior (fdcf3b71 até 1fb0dbb5)
O delta não toca `.github/`, `Dockerfile*`, `compose*` nem IaC: só `tests/pesos-d4.json`, `docs/engineering/achados-recorrentes.md` (AR-16) e `docs/qa/release-0.50.3.md`. O A1 anterior (bloqueante, peso de 255.7 s acima do teto de 225 s) está resolvido: `test_conferencia_dois_pedidos` foi dividido em `ReprovadoEscondido` (104.8 s) e `AnexoDoBriefDoPortao` (53.5 s), com o módulo em 97.4 s, todos abaixo do teto (R-TETO). As 10 partes da suíte passaram (a mais longa, 6m21s).

## Afrouxamento
afrouxamento real: sim

| PR | Regra | Afrouxamento real |
|---|---|---|
| #1579 | R-CONFORMIDADE | sim (recusa linha DECISÃO DO DONO à mão) |
| #1581 | R-CONFORMIDADE, R-BRIEF | sim (selo em paralelo sem quebra) |
| #1583 | R-CONFORMIDADE, R-QA | sim (guarda `if` do selo, ramo provado por mutante) |
| #1578, #1582, #1589, #1591, #1593, #1597 | rótulo `afrouxa-regra` | não declarado; fora do meu domínio, não reavaliei |

Tabela conforme o parecer de QA e o corpo do PR 1605. No pipeline, o #1583 só estreita o selo (mais condição, não menos): não vejo afrouxamento no `ci.yml` além do declarado.

## CI
No head 1fb0dbb5 (run 50537077949): suíte partes 1 a 10 de 10, bateria (passos, python 3.14, verificações longas, pareceres, suíte verde), instalação 3.14, mutação das specs, árvore já provada e catraca (conferência) passam. Ficam fora `bateria` e `catraca` finais, que esperam o parecer ou o rótulo.
