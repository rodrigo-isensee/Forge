---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-250-commits
commit: b394e8cbafff3974f31eee0151e461cdc3a7c27f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (PR 1454, Publicações do PR com 250 commits ou mais, E1.1966)

## Escopo lido
- Base-sha a516d1eac3fcf0b31920be00b2ff52b142a59139; um commit sobre ela, b394e8cb `fix(ci): passo Publicações do PR lê além de 250 commits pelo git, falha fechada (v049 E1.1965)`.
- Arquivos: `.github/workflows/ci.yml` (+7 -1, linhas 704 a 710), `tests/test_ci_workflow.py` (+69 -2, 6 testes novos e o `head` em `rodar`), `changelog.d/v049-pareceres-250-commits.md` (novo). Classe C (`forge-check pr`: protegido da catraca, `.github/workflows/ci.yml`).

## Conferência
- Desenho certo: o job `bateria (pareceres)` faz checkout com `fetch-depth: 0` (ci.yml:110) do ref de integração do PR, e o passo seguinte já usa `HEAD^1` como base (ci.yml:737); `HEAD^1..HEAD^2` é o mesmo conjunto que a API de commits do PR lista. A falha fechada se mantém: segundo pai diferente do `HEAD_SHA` (707), `git` com erro (708, sob `pipefail`), forma, mínimo de 250 e teto de 1000 (709), e o head na lista (711). Abaixo de 250 o caminho da API não muda.
- Testes afetados rodados na cópia do revisor: `python3 -m unittest tests.test_ci_workflow.PublicacoesDoPr`, 20 testes, OK (40,9 s). O de 295 commits cai sem a mudança (relato do autor; o mutante PA-M2 da spec abaixo é quem o deveria provar).
- ci: b394e8cbafff3974f31eee0151e461cdc3a7c27f vermelho (`gh pr checks 1454`: `suíte (python 3.12, parte 5/10)` e `parte 6/10` em fail, parte 7 pendente na leitura). As duas falhas são deste diff e se reproduzem local (S1 e S2).
- Guardas do diff: 706 (`if ... -ge 250`), 707, 708 e 709 (`|| falha`); nenhum mutante declarado para elas, e a spec que cobria a linha trocada ficou órfã (A2, A3).

## Achados
- A1 (bloqueante) tests/test_ci_workflow.py:464 · `subprocess.run(["git", "checkout", ...])` sem `env=` quebra a regra do ponto único de git em teste (test_ambiente_git.LeituraEstatica, CI parte 5/10 vermelha); use o ajudante do ponto único com ambiente limpo, como os demais testes, também nos git de `pr_grande`.
- A2 (bloqueante) tests/mutantes/v049-catraca-publicacoes-ci-a1.json:16 · o mutante PA-M2 procura `-lt 250 ]`, que o diff tirou do ci.yml:704; test_forge_mutante.ConferirTodas reprova (CI parte 6/10 vermelha). Realinhe o `de` à linha nova (`-ge 250 ]`) com teste que o mate.
- A3 (bloqueante) .github/workflows/ci.yml:707 · guardas novas em controle (classe C) sem mutante declarado: 706, 707, 708 e 709 pedem um mutante por linha na spec do item, cada um com o teste do ramo de falha que já existe (head diferente, 240 contra 300, 1001, sem repositório).
- A4 (recomendado) .github/workflows/ci.yml:722 · o comentário A6 ainda diz "no máximo 300" leituras de statuses; com o teto novo são até 1000, perto do limite de 1000 chamadas por hora do token do job; diga o teto novo e o risco de rate limit (que cai fechado).

## Sondas
- S1 · python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico · espera: OK · obtido: FAIL, test_ci_workflow.py:464 git sem env=
- S2 · python3 -m unittest tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes · espera: OK · obtido: FAIL, tests/mutantes/v049-catraca-publicacoes-ci-a1.json PA-M2 fora da fonte

## Contagem
bloqueante: 3 · recomendado: 1

## Parecer
Reprovado. A correção do ci.yml está certa e mantém a falha fechada, mas o CI do head está vermelho por duas falhas que o próprio diff causa (A1, A2) e as guardas novas de controle não têm mutante declarado (A3). A volta é só em teste e spec; o ci.yml não precisa mudar além do comentário (A4, recomendado).
