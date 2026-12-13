---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1922, PR 1447, prova de mutação no CI)

Gatilhos: CI/workflow (jobs novos e agregador do check exigido), controle do Forge (JOBS_DO_AGREGADOR, asserção F6).

Escopo lido: o diff `e1586482..27c9c9ef` inteiro (8 arquivos: `.github/workflows/ci.yml`, `bin/forge-check`, a spec M6 de `v046-ci-lote-e1`, `tests/test_ci_mutacao_job.py`, `test_suite_partes`, `test_ci_local`, `test_catraca`, o fragmento de changelog), mais `bin/forge-mutante` (saídas e modo `--base`) e `checks_ruins` em `bin/forge-check`.

- ci: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42 verde (todos os checks do head em pass ou skipping; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono)

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 2 (A1, A2) · informativa 1 (A3). Veredito: reprovado (A1 e A2 são defeitos provados por sonda em controle do Forge).

## Achados
- A1 (bloqueante) bin/forge-check:12406 · o check real da matriz se chama `mutação (specs do diff) (<spec>)` (o GitHub anexa o valor da matriz ao name sem expressão de matrix, ci.yml:835); o par exigido exato nunca casa e o pronto acusa ausente (S1). Falha fechada, sem bypass.
- A2 (bloqueante) tests/test_suite_partes.py:786 · a nova F6 só lê blocos de job com id `[a-z-]+` (linha 581) e ignora o topo do ci.yml: job `mutacao2` logo após `mutacao` ou `defaults.run.shell` no topo rodam o forge-mutante e a asserção passa (S2, S3); a antiga, no texto todo, pegava.
- A3 (recomendado) .github/workflows/ci.yml:828 · não explorável: spec com nome fora de `[A-Za-z0-9._-]` ou em subpasta é descartada em silêncio e a perna vazia passa; o autor ganharia o mesmo omitindo a spec, e o diario.yml roda todas. Melhor: listar e reprovar o nome descartado.

## Sondas
- S1 · `checks_ruins(".", {"number":1447,"baseRefName":"develop"}, fora=FORA_DA_ENTREGA, mais=JOBS_DO_AGREGADOR)` no head 27c9c9ef · espera: [] (o job da matriz em pass) · obtido: ['CI/mutação (specs do diff) (exigido, ausente)']
- S2 · ci.yml com `  mutacao2:` (passo `bin/forge-mutante tests/mutantes/*.json`) inserido antes de `  agregador:`, lido pelo split da linha 581 · espera: F6 reprova · obtido: lista ['mutacao'], F6 passa
- S3 · ci.yml com `defaults: run: shell:` no topo chamando `bin/forge-mutante tests/mutantes/*.json` antes de `{0}` · espera: F6 reprova · obtido: lista ['mutacao'], F6 passa

## Detalhe dos achados
**A1** · evidência: `bin/forge-check:12406` exige `CI/mutação (specs do diff)`; `ci.yml:835` declara `name: mutação (specs do diff)` num job com `strategy.matrix` (ci.yml:843-845), e `gh pr checks 1447` no head lê `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)`. O comentário de ci.yml:836 ("nome fixo") não vale em execução. `checks_ruins` casa o nome exato, então todo PR com spec no diff fica com a prova do pronto reprovada por "ausente". Caminho de ataque: nenhum (falha fechada); é defeito provado no controle. Severidade baixa. Correção mínima: dar ao `name` do job uma expressão de `matrix` que produza o texto fixo (o GitHub só anexa o valor quando o name não tem expressão de matrix), por exemplo `name: "mutação (specs do diff)${{ matrix.spec && '' || '' }}"`, e provar com o nome lido no `gh pr checks` de um PR com spec e de um sem (perna vazia); ou, alternativa, casar por prefixo no `checks_ruins` só para esse par. Os duplicados (uma perna por spec) já reprovam se uma não estiver em pass (`checks_ruins`, laço dos pares). Esforço P. Dono: devops-engineer (ci.yml) ou autor do PR.

**A2** · evidência: `tests/test_suite_partes.py:581` monta `self.jobs` só depois de `\njobs:\n` e só com id `[a-z-]+`; um id com dígito ou sublinhado (válido no Actions) cola no bloco do job anterior; `:786` confere só esses blocos. Caminho: um PR futuro (ou um agente) acrescenta outro job ou um `defaults.run.shell` no topo que roda o forge-mutante; a guarda F6, pedida no ataque 4 do brief, não reprova. Ganho: mutação pesada fora do job declarado (custo de tempo de CI e quebra da decisão de os mutantes rodarem no diário), sem segredo. Severidade baixa. Correção mínima, as duas juntas: (a) o split de job com o id inteiro do Actions, `^  [A-Za-z0-9_-]+:\n`, em `:581` (e o mesmo em `:868`, que tem a mesma forma); (b) a contagem no texto inteiro igual à do job: `self.assertEqual(self.texto.count("forge-mutante"), self.job("mutacao").count("forge-mutante"))` além da lista atual. Hoje o ci.yml tem 2 ocorrências, as duas no job `mutacao`. Esforço P. Dono: qa-engineer (teste) ou autor do PR.

**A3** · evidência: `ci.yml:828`, o `grep -E '^tests/mutantes/[A-Za-z0-9._-]+\.json$' || true`. Sonda local (passo real extraído pelo `tests/test_ci_mutacao_job.py`): `$(touch PWN).json`, `a;id.json`, `` `id`.json ``, `a b.json`, nome com quebra de linha e nome com `"},{"spec":` dão a matriz vazia; `..json` e `-x.json` passam e ficam dentro de `tests/mutantes/`. Não há injeção, mas o descarte é silencioso. Correção sugerida: com nome descartado, o passo lista e sai 1. Esforço P. Dono: devops-engineer.

## Resultado dos ataques do brief
1. **Injeção pelo nome da spec:** não injeta. O nome passa por `env: SPEC` (ci.yml:856) e é citado entre aspas (ci.yml:860); a lista só aceita `tests/mutantes/<[A-Za-z0-9._-]+>.json` (ci.yml:828), sem barra, então não sai da pasta; o JSON da matriz vai numa linha ao `GITHUB_OUTPUT` (sem quebra possível pelo filtro). Sonda local: nenhum comando rodou (arquivo `PWN` ausente). O forge-mutante ainda valida `arquivo` da spec (relativo, sem `..`, `resolve()` dentro da cópia). O código executado é o do próprio PR, a mesma confiança das partes da suíte. Resultado: ok (A3 recomendado).
2. **Segredo, rede paga, cache, permissões:** os dois jobs têm `permissions: contents: read` (ci.yml:811, 841), checkout com `persist-credentials: false` (819, 850), nenhum `secrets.`, nenhum `actions/cache`, `cache:` nem artefato; o setup do interpretador sem cache. Gatilho só `pull_request` (sem `pull_request_target`). Repositório público: minutos de runner hospedado sem custo (R-CUSTO). A matriz não tem teto além do da plataforma (uma perna por spec mudada); sem custo em repositório público, fica como observação. Resultado: ok.
3. **Cancelado, pulado ou sobrevivente não fica verde:** o agregador tem `always()` e exige `success` literal de `mutacao-lista` e `mutacao` (ci.yml:869, 887), e o sufixo de espera do nome também; `skipped` só é aceito para `pareceres` fora de PR. O forge-mutante sai 1 com sobrevivente e 2 com sem veredito, spec inválida, nenhum mutante no diff ou recusa de carga; spec mudada põe todos os mutantes dela na rodada. Matriz com uma perna vermelha ou cancelada dá `failure`/`cancelled` ao job. A perna vazia passa por dentro do passo (nunca `skipped`). `tests/test_ci_local.py` executa o passo do agregador com cada variável em failure. Resultado: ok; mas a prova do pronto pelo nome do check está quebrada (A1).
4. **F6 não deixa outro job rodar o forge-mutante:** falha (A2, sondas S2 e S3).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais (passo real da lista e `checks_ruins` com o PR 1447), `gh pr checks`. Ausentes no PATH (lacuna, R-CUSTO): zizmor, actionlint, gitleaks.
