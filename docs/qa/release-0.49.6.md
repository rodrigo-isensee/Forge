---
tipo: qa
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496b
commit: 4c2d09e76024e04de58cdf29183c6113e250407b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: release-0.49.6 (leva origin/main..4c2d09e7, topo novo do PR 1409)

- ci: 4c2d09e76024e04de58cdf29183c6113e250407b verde

Refeito sobre o parecer anterior da leva (head b0f4d678, PR 1395, aprovado e mesclado na develop). O delta é o que os PRs 1404 (erros-le-arquivados), 1405 (arquivar-historico) e 1409 (junção dos fragmentos v051 ao CHANGELOG) trouxeram: b0f4d678 é ancestral do head. No `gh pr checks 1409` do head 4c2d09e7 estão em pass bateria (passos, pareceres, verificações longas, python 3.14, suíte verde falta parecer), instalação, suíte partes 1 a 10, teto de pulados, catraca e catraca (conferência); só `bateria (espera parecer)` está pendente, e ele espera este parecer. Sem suíte nem mutação aqui (R-QA, classe C): visão da leva contra a main.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a leva é os itens da 0.49.6 mais os do delta, sem item a mais ou a menos | CT-01: `git diff --name-status origin/main..HEAD -- docs/qa`: pareceres de QA novos = os 21 anteriores mais `v051-arquivar-historico` e `v051-erros-le-arquivados`; CHANGELOG `## [0.49.6]` com 3 Adicionado, 7 Alterado, 12 Corrigido (22 entradas = 20 anteriores + 2 do delta); `changelog.d/` só com README.md | fragmento esquecido ou sobrando | passou |
| cada item tem parecer de QA aprovado, sem bug aberto | CT-02: os dois pareceres novos com `parecer: aprovado`, bugs 0/0/0/0 e linha `- ci:`; os dois relatos em `docs/qa/bugs/` (fstring-sem-sanitizador, teste-erros-dobra-com-a-develop) estão marcados FECHADO no head que os corrigiu | bug alto aberto na leva | passou |
| frontmatter e blocos de achados válidos | CT-03: `forge-check docs --base develop` | frontmatter inválido | passou |
| versão igual nos dois manifestos e no CHANGELOG | CT-04: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.6, sem diferença contra b0f4d678; seção `## [0.49.6] - 2026-12-10` | manifesto divergente | passou |
| as specs de mutante da leva apontam o trecho no lugar | CT-05: `bin/forge-mutante --conferir --base origin/main` rc=0: "o trecho de cada spec do diff está no lugar" (inclui `tests/mutantes/v051*.json` e a mudança em `v048-forge-erros-8.json`) | spec velha que não casa | passou |
| código novo restrito ao que os itens declaram | CT-06: no delta sobre b0f4d678 o código é só `bin/forge-check` (+90, `arquivar-historico`), `bin/forge_erros.py` (leitura dos arquivados) e `bin/forge-testes` (4 linhas), cada um com entrada no CHANGELOG; o 1409 só junta fragmentos | mudança sem item | passou |
| CI do head | CT-07: ver a linha `ci:` | check vermelho | passou |

## Observações
- Os pareceres de QA dos PRs 1404 e 1405 (aprovados, com mutantes e vermelho antes do verde) valem para o item; aqui só a visão da leva, sem retestar item a item.
- Nenhum achado `recomendado` dos itens se agrava na soma da leva.
