---
tipo: qa
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496
commit: b0f4d6788bb029ca854ded07a7502ba127269d91
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: release-0.49.6 (leva origin/main..b0f4d678)

- ci: 197317d1802e725bc3c20e3dc21ee8e32d803c65 verde via b0f4d6788bb029ca854ded07a7502ba127269d91

O Revisar-sha 197317d1 (a marca) é ancestral do head b0f4d678; o diff entre os dois é só `docs/qa/`, `docs/reviews/` e `docs/security/` (os pareceres da marca, G3.7). No run de b0f4d678 (PR 1395, `gh pr checks`) estão em pass: bateria, bateria (passos, pareceres, verificações longas, python 3.14), instalação, suíte partes 1 a 10, teto de pulados, catraca e catraca (conferência). Sem suíte nem mutação aqui (R-QA, classe C): a visão é a da leva inteira contra a main.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2: a leva é os 20 itens da 0.49.6 mais a marca, sem item a mais ou a menos | CT-01: `git diff --name-status origin/main..b0f4d678 -- docs/qa`: 21 pareceres de QA novos (20 de item mais o da marca); 20 entradas na seção `## [0.49.6]` do CHANGELOG.md; `changelog.d/` só com README.md | item sem parecer, fragmento esquecido | passou |
| cada item tem parecer de QA aprovado, sem bug aberto | CT-02: nos 21 pareceres, `parecer: aprovado` em todos, `bugs_criticos/altos/medios/baixos` sem valor diferente de 0, e 21 linhas `- ci:`; `docs/qa/bugs/` sem arquivo na leva | bug alto ou crítico escondido | passou |
| o frontmatter dos pareceres da leva é válido | CT-03: `forge-check docs` na cópia do head: `docs: ok` | frontmatter ou bloco de achados inválido | passou |
| versão igual nos dois manifestos e no CHANGELOG.md | CT-04: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` 0.49.5 -> 0.49.6 (única linha mudada em cada); seção `## [0.49.6] - 2026-12-10` com 2 Adicionado, 6 Alterado, 12 Corrigido | manifesto divergente | passou |
| as specs de mutante da leva apontam o trecho no lugar | CT-05: `bin/forge-mutante --conferir --base origin/main` rc=0: "o trecho de cada spec do diff está no lugar" (41 arquivos em `tests/mutantes/` mudados; é conferência de texto, não rodada de mutantes) | spec velha que não casa com o código | passou |
| código da leva restrito ao que os itens declaram | CT-06: arquivos fora de docs/ e tests/: `bin/forge-abrir-pr`, `forge-check`, `forge-copia`, `forge-mutante`, `forge-testes`, `forge-vigiar-ci`, `hooks/_comum.py`, `pesado.py`, `salvar.py`, `scripts/abrir-pedido-release.py`, `skills/esperar-estado`, `skills/qa-testing/comandos.md`, `docs/fechamento-integrador.md`, manifestos e CHANGELOG; cada um tem entrada correspondente no CHANGELOG (abrir-pr, check, copia, mutante, testes, vigiar-ci, hooks, abrir-pedido-release, esperar-estado, qa-testing) | mudança sem item | passou |
| regra afrouxada na leva está declarada | CT-07: a leva traz o `[afrouxa-regra: COPIA-VARRER-SECO A7]` (forge-copia varrer, item copia-varrer-hookspath) com parecer aprovado do portão próprio; a tabela das regras afrouxadas é do review (E2.1) | afrouxamento sem rótulo | passou |
| CI da leva | CT-08: ver a linha `ci:`: todos os checks exigidos em pass no run de b0f4d678 | check vermelho | passou |

## Observações
- Os 20 itens têm cada um os três pareceres aprovados (conferido em CT-02 para o QA); não retestei item a item, só a visão da leva.
- Achados `(recomendado)` dos pareceres dos itens seguem como cartões depois do merge (R-QA); nenhum é bloqueante e nenhum se agrava na soma da leva.
- Corrida de run: o commit 543d9141 (outro parecer da marca) chegou à branch durante esta rodada; só toca `docs/`, fora do domínio do QA.
