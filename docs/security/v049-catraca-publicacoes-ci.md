---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: d76871e85fefb5083cd532f7455ac04f72fdd37a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (E1.1080, PR 1340, PR-2 do desenho catraca-aprovado-forjado)

Gatilhos: workflow de CI (`.github/workflows/ci.yml`, arquivo protegido), permissões do token, leitura da API do GitHub como entrada da conferência de autoria de parecer.

## Resumo
Base `a26f36fb`, head `d76871e8`; primeira rodada da segurança neste PR (li o delta inteiro desde a base). Os commits depois do head (90aad833, 332d24b7) só trazem os pareceres de review e QA.

- ci: d76871e85fefb5083cd532f7455ac04f72fdd37a verde

O que confere:
- **Token no passo:** `GH_TOKEN` só no `env:` do passo de publicações (ci.yml:675), nunca no job (guarda CI-GUARDA-PERMISSOES-ENV, `tests/test_ci_local.py`). O passo só roda `gh` e `jq` do runner; nenhum código do PR executa com o token (checkout com `persist-credentials: false`). O passo seguinte segue com `env -u TOKEN_DE_LEITURA` no script (ci.yml:732). Gatilho `pull_request`, não `pull_request_target`; nenhum `${{ }}` dentro de `run:` (tudo por `env:`).
- **Permissões:** `statuses: read`, `issues: read` e `pull-requests: read` (ci.yml:657-659), todas de leitura, no job, e o token não chega a código não confiável. `pull-requests: read` é a que a leitura de `pulls/<n>/commits` pede; aceito o desvio do autor.
- **JSON como entrada não confiável:** corpo de comentário, descrição e `target_url` de status (de qualquer conta) só passam por `jq` para arquivo, nunca pelo argv nem pelo log (sem injeção de comando do runner pelo corpo). O sha só vira caminho da API depois da forma `^[0-9a-f]{40}$` (ci.yml:697; teste `test_a8_commit_fora_da_forma_nao_vira_caminho_da_api`). A conta (`creator.login`, `user.login`) segue no JSON e a escolha da dona fica no script (A5; `test_a5_status_de_outra_conta_segue_no_json_e_nao_vale`).
- **Falha fechada:** API que falha, página que não é lista, objeto de objetos e 3 páginas cheias derrubam sem deixar JSON (`rm -f` antes, `mv` atômico no fim; testes `test_a8_*`, `test_a7_*`). Exceção: o A1 abaixo.
- **`--help` da base:** decide o script da base (confiável); na introdução decide o do PR, que já controla o próprio script. Sem efeito até o PR-4.

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:696 · a API de commits do PR para em 250 (página 3 com 50 itens, menor que 100): PR com mais de 250 commits grava o JSON sem os mais novos nem o head e sai 0 (S1). Fura a falha fechada A8 e o contrato (1) do PR-1: o failure mais novo some e um success antigo vale no PR-4

## Sondas
- S1 · passo de publicações (run de ci.yml) com o gh falso dos testes servindo 300 commits como a API real (páginas de 100, 100 e 50) · espera: rc 1 sem publicacoes.json · obtido: rc 0, "publicações: 250 commits", JSON com 250 commits e sem o head

## Detalhe dos achados
**A1.** Evidência: ci.yml:696 lê `repos/$BASE_REPO/pulls/$PR_NUMBER/commits` e `ler` (ci.yml:684) só acusa truncamento com 3 páginas cheias. A documentação da API (endpoint "List commits on a pull request") diz "Lists a maximum of 250 commits for a pull request": a terceira página vem com 50 e `ler` devolve 0. A lista sai em ordem cronológica, então os que somem são os mais novos, o head incluso. Caminho de ataque (quem tem push na branch, o ator do desenho): com o PR-4 ligado, `conferir_publicacao` (`tests/catraca.py`) escolhe o status mais novo da dona só entre os commits da lista; o autor enche a branch com commits vazios depois de um `success`, o revisor reprova um commit além do 250.º, o autor devolve o texto do parecer aprovado e o `failure` mais novo não entra na conta (E1 da ADR 0019: "o failure mais novo barra"). Hoje o JSON não é lido, mas o passo é a falha fechada que o PR-2 entrega (A8) e o contrato (1) do parecer de segurança do PR-1 pede a lista inteira. Severidade: média (fura a conferência de autoria no PR-4; hoje dormente). Correção mínima, depois de ci.yml:697: (a) `[ "$(jq length <<<"$commits")" -lt 250 ] || falha "PR com 250 commits ou mais (a API lista só 250)"`; (b) `HEAD_SHA: ${{ github.event.pull_request.head.sha }}` no `env:` do passo e `jq -e --arg h "$HEAD_SHA" 'index($h) != null' <<<"$commits" > /dev/null || falha "head fora dos commits lidos"` (pega também o force-push entre o evento e a leitura). Testes: páginas de 100, 100 e 50 dão rc 1 sem JSON; lista sem o head dá rc 1 sem JSON; o mutante que tira cada guarda morre. Esforço: P. Dono: o autor do PR (workflow: devops-engineer escreve; ci.yml protegido, rótulo do dono).

**Para o PR-4 (sem achado aqui; vai ao dono pelo Jarvis):** o teto de 3 páginas nos comentários (ci.yml:705) é decisão do desenho (A8), mas num repositório público qualquer conta do GitHub pode comentar: 300 comentários num PR deixam o job `pareceres` vermelho até o dono apagar ou ocultar comentários ou trancar a conversa. Disponibilidade só, sem aprovação forjada; o critério de reversão da Emenda CA (leitura que falha em mais de 1 de 10 rodadas) cobre a medida. Também: uma leitura de statuses por commit (até 250 chamadas por rodada) gasta o limite de chamadas do token do repositório; o A6 já mede.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `git diff`, `gh pr checks 1340` e a lista de checks do d76871e8 (todos verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`), a documentação da API do GitHub, a sonda S1 sobre os ajudantes do próprio `tests/test_ci_workflow.py` (sem rede). Rodados aqui, um por vez, com `FORGE_SUITE_PROCS=1`: `tests.test_ci_workflow.PublicacoesDoPr` (11 OK), `tests.test_ci_workflow.PassaPublicacoesSoSeOScriptDeclara` (2 OK), `tests.test_ci_local.LeituraDosWorkflowsTest` (16 OK). Lacuna: zizmor, actionlint e gitleaks não estão no PATH da estação; não instalados (`R-CUSTO`). O delta não traz segredo (fixtures sintéticas, token só por `${{ github.token }}`).
