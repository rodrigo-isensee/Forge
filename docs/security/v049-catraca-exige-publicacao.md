---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-exige-publicacao
commit: a685bd4b4c73dd76709bdcc2ac7670c816cad18c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1778, PR 1432, PR-4 do CATRACA-APROVADO-FORJADO, head a685bd4b)

Gatilhos: controle do CI (modo pareceres de `tests/catraca.py`, arquivo protegido), fronteira espera × defeito do portão de pareceres, JSON das publicações do PR como entrada não confiável.

## Resumo
Primeira rodada, intervalo `8e4a6898...a685bd4b` (7 arquivos). Lidos: `tests/catraca.py` (diff inteiro e `conferir_publicacao`, `pareceres_que_nao_aprovam`, `violacao_de_fork`, `_main`), `tests/test_catraca_autoria.py`, o trecho mudado de `tests/test_catraca.py`, as três specs de `tests/mutantes/v049-e1819-{4,5,6}.json` e, para a fronteira, o passo de publicações e o passo pareceres de `.github/workflows/ci.yml:674-746` (sem mudança neste PR).

- ci: a685bd4b4c73dd76709bdcc2ac7670c816cad18c verde

Os "S-1 a S-5" do brief não existem com esse nome nos documentos do cartão; a revisão seguiu os ataques A1 a A8 do desenho (`docs/arquitetura/catraca-aprovado-forjado.md`, seção Ataques) e a falha fechada sem `--publicacoes`.

Por ataque (ponta a ponta, repositório git temporário e JSON):
- A1, sem publicação: `falta` vira espera (`tests/catraca.py:2569`), só com o parecer que aprova (`:2446`); status de outro texto vira defeito (`:2484`). Testes `Abusos.test_a1_*`; o defeito vence a espera (`:2587`, `test_a1_defeito_domina_a_espera`).
- A2: `commit:` fora dos commits do PR (`:2473`) e PR do `target_url` (`:2479`) são defeito. Testes `test_a2_*`.
- A3: contexto pela lista fechada; status no contexto errado não entra no filtro e fica em espera (`test_a3_status_de_outro_contexto_espera`).
- A4: autor e committer não são lidos (`test_a4_autor_do_commit_nao_prova_autoria`).
- A5: a dona vem do `BASE_REPO` (`:2405`, `:2728`), nunca do `HEAD_REPO`; o fork já recusa antes (`violacao_de_fork`). Testes `test_a5_*` e `test_a5_fork_com_a_conta_do_fork_reprova`.
- A6 e A7: comentário editado e `failure` mais novo (inclusive com o mesmo texto) são defeito. Testes `test_a6_*`, `test_a7_*`.
- A8 e falha fechada: arquivo ausente, vazio, truncado, aninhado acima do teto (`json_raso`), raiz, commits, statuses, id ou comentários fora da forma, número do PR fora de `[0-9]+` (`:2551`, sem sinal nem espaço) e opção ausente (`:2549`) dão rc 1, sem espera nem traceback. Sem parecer que aprova, a leitura não pesa (`test_sem_parecer_que_aprova_nao_le_as_publicacoes`). As mensagens dizem só o tipo da exceção, sem repetir a entrada.

No CI, o passo pareceres roda o script da base e só passa `--publicacoes` quando o `--help` da base o declara (`ci.yml:739`); o passo de publicações derruba o job antes de faltar o arquivo (`ci.yml:688`, `:701-704`). O script segue sem token (`env -u TOKEN_DE_LEITURA`, `ci.yml:741`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática; `tests.test_catraca_autoria` (54 OK) e `tests.test_catraca.ParecerReprovadoBarraSempre` e `EsperaNaoEVermelho` (72 OK) rodados aqui; `forge-mutante` nas três specs do PR: 19 de 19 mortos no a685bd4b (guardas em `tests/catraca.py:2446`, `2472-2490`, `2549-2587` e `2728`). CI pelos checks do head: concluídos e verdes, e2e de instalação incluso; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`; o `catraca (conferência)` em falha é da rodada anterior, com o seguinte verde. Lacuna: gitleaks, zizmor e actionlint fora do PATH; não instalados (`R-CUSTO`). O diff não traz segredo.
