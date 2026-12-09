---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 0b708abf400586bea4dca055823570f944315918
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (E1.1088, PR 1340, volta no head 0b708abf)

Gatilhos: workflow de CI (`.github/workflows/ci.yml`, arquivo protegido), permissões do token, leitura da API do GitHub como entrada da conferência de autoria de parecer.

## Resumo
Revalidação por delta (`forge-check parecer delta`), intervalo `d76871e8..0b708abf`. No domínio só `.github/workflows/ci.yml` (+4 linhas no passo de publicações); fora do domínio, lidos para conferir a prova do A1: `tests/test_ci_workflow.py` e `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`. A rodada anterior (reprovada no d76871e8) fica no git.

- ci: 0b708abf400586bea4dca055823570f944315918 verde

Delta lido:
- `HEAD_SHA` entra pelo `env:` do passo (ci.yml:678), sem `${{ }}` dentro de `run:`; o valor vem do evento `pull_request` e só vai ao `jq --arg` (sem injeção).
- ci.yml:700: 250 commits ou mais derruba (a API corta em 250; a 3.ª página com 50 já é truncamento).
- ci.yml:701: o head do evento tem de estar na lista (`index($h) != null`). Conferido no jq 1.8.1: sha presente rc 0; ausente, vazio, prefixo e lista `null` rc 1 (falha fechada também no force-push entre o evento e a leitura e na lista vazia).
- As duas guardas vêm antes de gravar qualquer arquivo; o `rm -f` do JSON no início segue valendo, então a falha não deixa `publicacoes.json`.

## Estado dos achados anteriores
- A1 (bloqueante) fechado: a sonda S1 (300 commits servidos em páginas de 100, 100 e 50) virou `test_a1_pr_com_300_commits_a_api_corta_em_250_e_derruba`, com o head dentro da lista para isolar a guarda de tamanho: rc 1, "falha fechada", sem JSON. Sem o head: `test_a1_lista_sem_o_head_derruba_mesmo_com_poucos_commits`; limite legítimo: `test_a1_com_249_commits_e_o_head_na_lista_passa`. Mutantes PA-M1 a PA-M4 (`tests/mutantes/v049-catraca-publicacoes-ci-a1.json`) apontam para esses testes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura estática, `jq` local (sonda de `index`), `gh pr checks 1340` (todos verdes no 0b708abf; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`). Rodado aqui com `FORGE_SUITE_PROCS=1`: `tests.test_ci_workflow -k PublicacoesDoPr` (14 OK). Lacuna: zizmor, actionlint e gitleaks não estão no PATH; não instalados (`R-CUSTO`). O delta não traz segredo.
