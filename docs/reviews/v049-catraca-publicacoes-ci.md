---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 98b35926a15e5ed854e21eae720b722cb689881d
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1069), PR 1340, PR-2 do desenho catraca-aprovado-forjado, volta 1

Base `a26f36fb`, head `98b35926`. Revalidação (H3, `R-REVIEW`): li só o delta de `forge-check parecer delta` (`952ba7d3..98b35926`, domínio código e testes): `.github/workflows/ci.yml`, `tests/mutantes/v047-ci-parecer-job.json`, `tests/mutantes/v049-catraca-publicacoes-ci.json`, `tests/test_ci_local.py` e `tests/test_ci_workflow.py`.

## Achados
- A5 (bloqueante) .github/workflows/ci.yml:730 · resolvido em parte: a spec nova cobre as guardas do passo de publicações, mas a guarda `if ... grep -q -e '--publicacoes'` segue sem mutante declarado; `forge-mutante --cobertura --base a26f36fb` sai 1 com `sem mutante · ci.yml:729`. Ela estava na lista do A5. Declare o mutante na spec do pedido.

## Sondas
- S1 · `forge-mutante` com spec de sonda trocando `grep -q -e '--publicacoes'` por `true` e por `false` em ci.yml:730, testes de `PassaPublicacoesSoSeOScriptDeclara` · espera: morreu (a guarda tem teste de comportamento) · obtido: os dois morreram

## Revalidação dos achados da rodada 1
- **A1 (resolvido):** os JSON vão por arquivo em `mktemp -d` no `RUNNER_TEMP` e por `--slurpfile`. Os commits passam por here-string (stdin), não pelo argv. O teste novo com três comentários de 60 mil caracteres passa, e o mutante que volta ao `--argjson` morre.
- **A2 (resolvido):** `tests/test_ci_local.py:352` e `:362` esperam as cinco permissões. Partes 1/10 a 10/10 estão verdes no CI do head.
- **A3 (resolvido):** o `de` e o `para` do teto de 5 min em `tests/mutantes/v047-ci-parecer-job.json` incluem as permissões novas e o passo `Publicações`. A parte 6/10 está verde.
- **A4 (resolvido):** `tests/test_ci_workflow.py:448` monta o `env` com `sem_manutencao`. A parte 5/10 está verde.
- **A5 (em parte):** `tests/mutantes/v049-catraca-publicacoes-ci.json` tem 14 mutantes, e todos morrem (`forge-mutante --processos 1`, rc 0). Falta a linha 730 (achado acima). Uma spec de 14 entradas sem o `-2.json` segue o precedente de outras specs da pasta (várias têm 16), e eu não a devolvo por isso.
- **A6 (recomendado, aceito como medida):** o autor não cortou a leitura. O log grava `publicações: <n> commits, <s>s`, e o teste confere esse formato. O teto das 3 páginas limita a leitura a 300 commits. Isso basta para o PR-4 decidir com o número real, como o próprio A6 pedia ("meça no PR-4"). Não vira cartão.
- **A7 (resolvido):** `jq -e 'type == "array"'` na página (ci.yml:688), com teste da página que é um objeto de objetos e mutante que morre.

## Verificação
- ci: 98b35926a15e5ed854e21eae720b722cb689881d verde
- `gh pr checks 1340`: a suíte (10 partes), os passos, as verificações longas, a instalação, `python 3.14` e a `catraca (conferência)` estão verdes. Ficam pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- `FORGE_SUITE_PROCS=1 python3 -m unittest`, um módulo por vez: `tests.test_ci_workflow` (30 OK) e `tests.test_ci_local` (78 OK).
- `forge-mutante --conferir --base a26f36fb` sai 1 só porque seis ids de mutante se repetem entre `v047-ci-parecer-job.json` e `v047-changelog-anexar.json`. Isso já existia antes, e o delta não muda os ids. Fica fora deste PR.

## Parecer
Reprovado. A1 a A4 e A7 estão resolvidos, e o A6 fica aceito como medição. Bloqueia só o resto do A5: a guarda do `--help` em ci.yml:730 já tem teste que mata o mutante (S1), mas não tem o mutante declarado, e a `--cobertura` reprova. A correção é uma entrada na spec. Na volta, leio só o delta.
