---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-verde
commit: 0db9e675d27e723499e352cd03266b41075fcb3c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-18
---
# Review de devops: v049 (ci-diario-verde, PR 1593, primeira rodada)

- ci: 0db9e675d27e723499e352cd03266b41075fcb3c verde
- afrouxamento real: não

## Achados
- A1 (recomendado) .github/workflows/diario.yml:137 · o peso do equilíbrio é o nº de mutantes da spec, não o tempo; spec com poucos mutantes e testes lentos pode ainda estourar a parte. A prova final é a execução verde do diário (tech-lead, após a junção).
- A2 (recomendado) .github/workflows/diario.yml:1 · `actionlint` e `zizmor` ausentes da estação; a validação estática do workflow ficou só no shellcheck e nos testes do CI (ferramenta ausente é achado; `scripts/preparar-estacao.sh`).

## Detalhes
Veredito: aprovado. Diff inteiro contra a develop lido (7 arquivos); o único arquivo de pipeline é `.github/workflows/diario.yml`.

- Mudança: a matriz do job `mutantes` passa de 3 para 4 partes e a divisão deixa de ser por índice (`% 3`) e vira por peso (maior spec primeiro, sempre na parte mais leve, empate pelo nome). Cada parte recalcula a mesma fatia de forma determinística, então a união das 4 partes cobre a fatia do dia sem repetição. A guarda de `PARTE` (1 a 4) falha fechado com saída 1.
- Tetos da decisão do dono de 11/12 (18:04): `timeout-minutes: 60` no job e `timeout 900` por spec seguem inalterados (linhas 91 e 154); a spec lenta continua nomeada no resumo (rc 124) e o laço segue. Nada de `continue-on-error`, `[skip ci]` ou teste pulado (`R-VERIFY`). A cobertura da fatia é a mesma, só repartida em mais jobs: não afrouxa. Os testes e a spec de mutantes que citavam "3" foram atualizados junto (matriz, mensagem da guarda, `if filtrada`), sem enfraquecer asserção.
- Segurança do workflow (checklist da skill `ci-cd`): `permissions: contents: read` no topo, `issues: write` só no job `cartao`; ações fixadas por SHA com a tag em comentário; sem `pull_request_target`; sem entrada não confiável em `run:`; `concurrency` presente (sem cancelar o diário, intencional); `timeout-minutes` em todos os jobs; sem escrita na `main` (`R-MAIN`). O job `cartao` continua com `needs` cobrindo os três jobs, e o resultado da matriz de mutantes (agora 4 jobs) segue agregado em `needs.mutantes.result`.
- Ferramentas: `shellcheck` presente (diretiva SC2086 já existente e justificada); `actionlint` e `zizmor` ausentes (A2).
- CI: `gh pr checks 1593` no head: tudo concluído e verde (suíte 10 partes, instalação 3.14, mutação das duas specs do diff, teto de pulados, árvore já provada), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono. Os `skipping` são jobs de push na develop, esperados em PR.
- Rótulo: o PR não tem rótulo `afrouxa-regra`; coerente com o afrouxamento real: não.

## Custo e rollback
Custo: repositório público, runner padrão gratuito (`R-CUSTO`); o diário roda 1 vez por dia, e o tempo total de mutantes é o mesmo, repartido em 4 jobs em paralelo (1 job a mais por dia). Nada de serviço, cache ou artefato novo. Rollback: reverter o commit do PR devolve a matriz de 3 partes; sem estado nem migração.
