---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: v049-mutacao-no-ci (PR 1447, E1.1923)

Head: o PR está em 2457e654, mas depois de 27c9c9ef só entraram dois commits de parecer (qa e tech-lead; `git diff --stat 27c9c9ef..2457e654` toca só docs/qa e docs/reviews). Sem código novo.

- ci: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42 verde (run 49169131434, conclusão success; os jobs `mutação (lista das specs)` e `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em success)
- contagem: 1 bloqueante, 0 recomendado

## Pipeline, fila e custo
- `mutacao-lista` (5 min) e `mutacao` (20 min): `permissions: contents: read`, ações fixadas por SHA com tag em comentário, `persist-credentials: false`, sem segredo, cache nem artefato (R-CUSTO). BASE_REF e SPEC passam por env, nunca interpolados em `run:`; a spec ainda é filtrada por regex `[A-Za-z0-9._-]+.json` direto sob `tests/mutantes/`.
- Tempo de fila: os dois jobs rodam em paralelo com a suíte (só `mutacao` depende de `mutacao-lista`, que leva 5 s); não entram no caminho crítico. Custo: uma perna extra por spec no diff (zero sem spec; a perna vazia gasta ~1 job curto). Repositório sem cobrança de minutos pelo desenho do CI atual; sem aumento relevante.
- Sem spec ou fora de PR para a develop: matriz `{"spec":[""]}`, a perna passa por dentro e nunca fica skipped. O `if:` exclui o push na develop, igual aos demais jobs de PR.
- Sem `continue-on-error`, `|| true` nem `[skip ci]` (R-VERIFY). Sobrevivente reprova a perna e o agregador.
- `fail-fast: false` na matriz: certo, mostra todos os sobreviventes de uma vez.

## Agregador
- `needs` ganhou `mutacao-lista` e `mutacao`; o script exige `success` nos dois, com `always()` mantido; cancelado ou pulado reprova. O nome do check `bateria` só perde o sufixo de espera com os dois em success. Não afrouxa.
- Testes alinhados (F6 de `test_suite_partes`, `test_ci_local`, `test_catraca`, M6 de `v046-ci-lote-e1`): conferi no diff; a troca do F6 para "só o job `mutacao` cita o forge-mutante" é estreita (igualdade de lista de um item sobre os blocos de job). Aceito.

## Achados
- A1 (bloqueante) bin/forge-check:12406 · `JOBS_DO_AGREGADOR` exige `CI/mutação (specs do diff)`, mas o job tem `strategy.matrix` e o GitHub acrescenta o valor da matriz ao nome: o check vivo é `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` (visto no run 49169131434 e em `gh pr checks 1447`). A comparação é por nome exato, então todo PR com spec no diff (e a perna vazia, com sufixo `()`) fica "exigido, ausente" no G3 do `forge-check pronto`. O comentário "nome fixo" em ci.yml (job `mutacao`) é falso para matriz. `test_forge_pronto` compara com o `name:` literal e não vê o sufixo; o teste de needs só expande `matrix.parte` (suíte). Correção mínima (escolha do autor): (a) tirar `CI/mutação (specs do diff)` da lista, pois o `bateria` já exige `mutacao` em success; manter `CI/mutação (lista das specs)`, que não tem matriz; ou (b) um job final sem matriz (`mutação (resultado)`, `needs: [mutacao]`, `if: always()`, exige success) e exigir esse nome. Em qualquer caso, um teste cujo fake traga o nome vivo com o sufixo da matriz. Dono: autor (melhoria/*; `.github/` e `bin/forge-check` de arquivo protegido pedem o rótulo `afrouxa-regra` do dono se a catraca marcar, avisar o `tech-lead`).

## Observações (não bloqueiam)
- A linha `suíte (push na develop, ... parte ${{ matrix.parte }}/10)` já existia na base (não é do PR).
- Mudança de `.github/`: o dono envia o push (token sem escopo `workflow`).

## Parecer
Reprovado só por A1; o desenho do job, da fila e do agregador está correto, e o resto do diff não afrouxa nada.
