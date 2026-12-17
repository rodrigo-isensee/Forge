---
tipo: qa
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 294ba50eaa5db520dcbe060e3c27eddb73a1d19f
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: release-0.50.2 (PR 1575, E2.2, leva origin/main..marca)

Classe C, 1ª rodada. Head `294ba50e`, base de integração `c047b2b4`. A leva traz os PRs 1563, 1564, 1566, 1567, 1568, 1569, 1570 e 1574 e dois commits da marca (versão e pesos da suíte).

CI do head: `gh pr checks 1575` no `294ba50e` tem a parte 2/10 da suíte vermelha (e, por consequência, o check `bateria`); as outras 9 partes, os passos, os pareceres, as verificações longas, o python 3.14, a instalação e a mutação das specs do diff estão verdes. Sem CI verde não há linha `ci:`, e o parecer não aprova.

## Achados
- A1 (bloqueante) tests/pesos-d4.json:376 · A marca regravou os pesos com test_forge_mutante em 235,6 s; o limite é 225 s (25% do teto do job). Falha test_pesos_teto no CI (parte 2/10) e local. Dividir o módulo ou regravar os pesos com FORGE_SUITE_MEDIR=1.

## Critério → teste → resultado
A leva não tem especificação própria: cada item foi aprovado pelo QA do seu PR (`docs/qa/v049-*.md`, `docs/qa/release-0.50.1*.md`). Aqui conferi o conjunto.

| Obrigação (item) | Teste ou prova | Fronteira protegida | Resultado |
|---|---|---|---|
| Suíte inteira do head verde | check-run da parte 2/10 e `bateria` do head | peso por módulo no teto de 25% | **falhou** (A1) |
| Pesos da suíte (marca) | `python3 -m unittest test_pesos_teto` na cópia, rodado de `tests/` | módulo acima de 225 s | **falhou**: test_forge_mutante pesa 235,6 s |
| AQ-5 só de pareceres (1570) | 20 mutantes das 3 specs `release-0501-catraca-so-pareceres*.json` | cada operando da guarda do AQ-5 (`bin/forge-check` 4116 a 4161 e 2536) | todos `morreram`, rc=0 |
| Selo e base no código (1574) | pareceres de QA, review e segurança do PR; mutação das specs do diff verde no CI | sha só no código sela; sha inexistente nos dois recusa; ancestral da base ou da branch | passou (CI das 5 specs do diff) |
| Agregador `bateria` só em PR (1563) | CI do PR 1575: `bateria (verificações longas)`, `bateria (passos)`, `bateria (pareceres)` verdes | dispatch e push não geram o nome exigido | passou |
| Fala com caminho (1566), registro de bug de QA (1568), `--inicio` do contador (1564), testes da catraca (1569), pareceres da 0.50.1 (1567) | pareceres aprovados de cada PR e suíte do head (9 de 10 partes verdes) | ver cada parecer | passou, salvo a parte 2/10 (A1) |

## Afrouxamento real (campo pedido pelo brief; critério do dono: sha só no repositório do código sela, sha inexistente nos dois segue recusado, nada aceita sha sem conferir que existe)
- PR 1570 (AQ-5 aceita o commit só de parecer do próprio PR): afrouxamento real: sim. O que a base recusava passa a ser aceito, mas só com sha40 fora do head, parecer aprovado, sha a revisar igual ao merge-base, commit no PR e, daí até ele, só pareceres do PR (modo, nome, branch, pedido e tipo conferidos). Sha inexistente segue recusado; os 20 mutantes da guarda morrem.
- PR 1574 (`--codigo-em` no selo e no Base-sha): afrouxamento real: não. A conferência de existência não saiu, só mudou de repositório: na linha canônica da cópia do parecer o sha tem de existir no código e ser ancestral do Base-sha ou da branch dele; fora dos dois segue recusado; só leitura; o código com o origin do controle é recusado. Mesma conclusão do parecer de QA do PR.
- PR 1568 (registro de bug de QA pela regra por commit, `entrega --pedido`): afrouxamento real: sim, estreito. Aceita o que a base recusava (docs/qa/bugs/ sem entrega conferida), só se cada commit muda apenas docs/qa/ e traz parecer de QA com `commit:` igual a Revisar-sha selado da branch e do pedido, fora da base e ancestral dele.
- PR 1566 (fala citada pelo caminho gravado): afrouxamento real: sim, estreito. A linha com o caminho `fala-AAAAMMDD-HHMMSS-NN.md` deixava de reprovar com "registro citado ausente" e vira informativa, com `(ausente)` quando o arquivo não existe; o padrão só casa dígitos ASCII (o bug de dígito Unicode foi corrigido no PR, `docs/qa/bugs/v049-fala-citada-digito-unicode.md`).
- PR 1563 (nome do agregador `bateria`): afrouxamento real: não. Aperta: fora de pull_request o nome vira `bateria (fora de PR)`.
- PR 1564 (`forge-contador --inicio`), PR 1569 (testes da catraca por fixture), PR 1567 (pareceres da 0.50.1): afrouxamento real: não. Medida nova e testes; nenhuma guarda mudada.

Quem põe o rótulo `afrouxa-regra` é o Jarvis; o parecer só informa os itens com `sim`: 1570, 1568 e 1566 (o brief citava 1570 e 1574; o 1574 sai como `não` pelo critério do dono).

## Execução
- `bin/forge-mutante` nas 3 specs de 1570: rc=0, 20 mutantes, todos `morreu`, nenhum sobrevivente (rev `294ba50eaa5d`).
- Parte 2/10 da suíte: a leitura do log do job foi bloqueada no sandbox (blob do Actions fora da lista de rede); a causa veio das anotações do check-run (`gh api .../annotations`) e foi reproduzida localmente com o módulo de teste dos pesos, que falha com a mesma mensagem.
- Vermelho antes do verde e mutação do diff: sem teste novo seu nesta rodada; os de cada PR têm os registros nos pareceres deles.
- E2E e acessibilidade: não se aplicam (CLI da fábrica, sem tela).

## Provas
- PQ-1: `git ls-remote origin refs/heads/melhoria/marca-0.50.2` = `294ba50eaa5db520dcbe060e3c27eddb73a1d19f`, igual ao Revisar-sha.
