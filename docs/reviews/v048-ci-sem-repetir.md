---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 6d3fdc2a07b4e528970586a62b48ef06ac3a5325
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.404, PR #1015, 1ª rodada, CI-SEM-REPETIR E14.373)

## Escopo lido
- Diff `6cf0da50..6d3fdc2a` (4 commits e o merge da develop): `.github/workflows/ci.yml` (20 linhas de código, abaixo do teto H1), `tests/test_ci_workflow.py` (novo), `tests/mutantes/v048-ci-sem-repetir.json` (11 mutantes), `changelog.d/v048-ci-sem-repetir.md` e `docs/devops/ci-tempos.md` (o ANTES).
- Pedido: um comportamento só, falha fechada em toda dúvida, nomes dos checks exigidos iguais e um passo de testes de docs que cubra o que o reaproveitamento deixaria de rodar.

## Checklist (regras de leitura)
1. Escopo: um comportamento só; os nomes dos checks não mudam; nenhum teste sai. Mas a cobertura do passo de docs não fecha (A1) e a guarda de "mesma base" não confere nada (A2).
2. Regras: o próprio ci.yml (linha 17) já tira do pulo por docs os modelos `_*` e `docs/security/{ameacas,aceites}/`; a exclusão nova pega `docs/security` e `docs/devops` inteiros e afrouxa essa regra (A1).
3. Legibilidade: o passo cabe num bloco com comentário; o jq longo da linha 278 junta 4 filtros sem teste (A4).
4. Falha fechada: `run` fora de `^[0-9]+$`, `verdes` diferente de 6, `ANTES` ausente ou fora do clone deixam `provada=false`; a cadeia (o run anterior também reaproveitado) só fica segura com a base conferida, e hoje não está (A2).
7. Testes: o passo roda de verdade num repositório descartável (bom); o `gh` falso ignora a consulta (A4); o módulo novo deixa a suíte vermelha (A3).
12. Falso de `gh`: mais frouxo que o script; responde o mesmo id para qualquer consulta, então os filtros `path`, `status`, `head_repository` e `base.sha` nunca são exercitados (A4).

## Verificadores
- ci: 6d3fdc2a07b4e528970586a62b48ef06ac3a5325 vermelho (run 46271401940, `suíte (python 3.12, parte 3/5)` em failure: `test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` com `test_ci_workflow.py:49`)
- Testes afetados, rodados aqui: `tests.test_ci_workflow` OK; `tests.test_ambiente_git.LeituraEstatica` FAIL, a mesma falha do CI (A3).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json --base 6cf0da50 --processos 1`: M1 a M4 e M6 a M11 morreram; M5 equivalente declarado (o `git diff` seguinte falha com rc 128 sem o commit).
- Segurança (docs/security/v048-ci-sem-repetir.md, reprovado no mesmo head) chegou aos mesmos dois defeitos de A1 e A2; cito sem refazer a parte dela.

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:277 · a exclusão tira docs/security e docs/devops inteiros, mas a suíte lê docs/security/_modelo.md (test_modelos_citados.py:47, test_achado_teto_doc.py:32) e pareceres reais (test_decisor.py:208), fora das 4 classes do passo novo: mudar esses arquivos pula o teste que quebraria (S1).
- A2 (bloqueante) .github/workflows/ci.yml:278 · o filtro "mesma base" lê `.pull_requests[].base.sha` do run anterior, que a API dá do estado atual do PR, igual ao BASE_SHA deste envio; com a develop avançada, reaproveita a suíte de outro merge (S2, S3). Confira a base do run anterior de outro jeito ou rode a suíte.
- A3 (bloqueante) tests/test_ci_workflow.py:49 · `self.env` não passa por `sem_manutencao` (tests/ambiente_git.py): `test_ambiente_git.LeituraEstatica` reprova e a parte 3/5 do CI do head fica vermelha (S4).
- A4 (recomendado) tests/test_ci_workflow.py:17 · o `gh` falso devolve o mesmo id para qualquer consulta; os filtros jq da linha 278 (path, completed, head_repository, base.sha) e o regex dos jobs nunca são exercitados nem têm mutante; faça o falso aplicar o jq sobre um JSON de runs.

## Sondas
- S1 · `git ls-files -- . ':(exclude)docs/reviews' ':(exclude)docs/qa' ':(exclude)docs/security' ':(exclude)docs/devops' ':(exclude)docs/pedidos' | grep -c '^docs/security/_modelo.md$'` · espera: 1 (o modelo lido pela suíte conta como código) · obtido: 0
- S2 · `gh api .../actions/runs?branch=melhoria/v048-fechar-merge-commit` (PR #1014 já mesclado) · espera: `pull_requests` de cada run com a base da época · obtido: `pull_requests` vazio nos 4 runs (o campo é o estado atual do PR, não do run)
- S3 · runs do PR #988 (02:44Z, 02:58Z, 03:01Z) e `gh pr view 988 --json baseRefOid` · espera: base de cada run independente do PR atual · obtido: os 3 com 9aace7c8, igual ao baseRefOid atual
- S4 · `python3 -m unittest tests.test_ambiente_git.LeituraEstatica` no head 6d3fdc2a · espera: OK · obtido: FAIL `test_ci_workflow.py:49: self.env não é montado com sem_manutencao`

## Parecer
Reprovado. A ideia e a forma (passo executado de verdade no teste, falha fechada nas guardas de evento, fork e contagem) estão certas, mas três defeitos provados impedem o merge:
- A1: a árvore de código tem de incluir o que a suíte lê. Sugestão: excluir só os pareceres, com o mesmo recorte da linha 17 (fora `_*`, `docs/security/{ameacas,aceites}/`) e sem os arquivos citados em teste, ou rodar no passo novo também os módulos que leem `docs/security` e `docs/devops`. Bloqueia.
- A2: a guarda de base não guarda. Sugestão: tirar a base do run anterior de algo gravado pelo próprio run (por exemplo, o `arvore` grava o BASE_SHA no resumo ou num artefato e o envio seguinte o compara), ou exigir que a develop não tenha andado desde o `created_at` do run anterior; na dúvida, `provada=false`. Bloqueia.
- A3: montar o ambiente pelo `sem_manutencao` e rodar `tests.test_ambiente_git` antes do envio. Bloqueia.
- A4 vira cartão depois do merge.
