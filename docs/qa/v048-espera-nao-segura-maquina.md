---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-espera-nao-segura-maquina
commit: 41d4c80c10783682ba05373ab1c40914168fdab6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: PR 1117, checagem Espera dispara pelo `workflow_run` (E14.1238)

Diff lido contra a develop (8 arquivos): `.github/workflows/espera.yml`, `tests/test_espera_amarela.py`, 4 specs de mutantes, `docs/protecao-de-branch.md`, fragmento de changelog. O head testado é o `41d4c80c1` (o brief traz o `295eab59`; o descendente só mexe nas specs de mutantes e o CI abaixo é do head atual).

- ci: 41d4c80c10783682ba05373ab1c40914168fdab6 verde via fb38ea8c45e2b1fbe8ed3cef2280c2e9c68f5263
  (`gh pr checks 1117`: suíte partes 1 a 10, bateria (passos, pareceres, python 3.14, verificações longas, espera parecer), instalação, teto de pulados, árvore já provada, catraca (conferência, espera rótulo): todos pass; os de push na develop aparecem como skipping, como esperado. O run `46785082536` tem `headSha` igual ao head. Não rodei a bateria.)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Job de espera verde grava `pending`, com o run verde ou não | `EsperaRoda.test_job_de_espera_verde_grava_pending_seja_qual_for_a_conclusao_do_run` | run `failure` (cancelado ou falho) com o job de espera verde | passou; vermelho na base |
| Fim da espera só vira `success` sobre `pending` antigo e com o agregador exato verde | `test_fim_da_espera_so_vira_success_...` | estado atual nenhum, success, failure; `bateria (python 3.14)` não vale | passou; vermelho na base |
| Run não verde ou fluxo desconhecido não mexe no sinal | `test_run_que_terminou_sem_ser_verde_...` | `cancelled`, `skipped`, `timed_out`, conclusão vazia, fluxo `Release` | passou; vermelho na base |
| API que não lê jobs ou status é vermelho (falha fechada) | `test_api_que_nao_le_jobs_ou_status_...` | rc 1 e nenhum POST | passou; passa também na base (herdado, a falha fechada já existia) |
| Consulta só dos jobs verdes do run do evento | `test_a_consulta_e_so_dos_jobs_verdes_...` | URL `runs/77/jobs` | passou; erro na base |
| Nenhum laço de espera (sem `sleep`, `while`, lista de runs, matriz, teto 5 min) | `test_nenhum_job_fica_em_laco_de_espera` | 4 caminhos do script e o YAML | passou; vermelho na base |
| Gatilho `workflow_run` de CI e Catraca, só `pull_request` do próprio repositório, fora Dependabot | `FixacaoDoWorkflowDeEspera.test_7_...` | `if` por igualdade exata do texto | passou; vermelho na base |
| Concorrência por head e fluxo, sem cancelar | `test_7b_...` | `cancel-in-progress: false` | passou; vermelho na base |
| Supressão do zizmor só na linha do gatilho, sem `uses:` | `test_7c_...` | uma supressão, nenhum checkout | passou; vermelho na base |
| `HEAD_SHA` é o head do run, um POST só | `test_6_...` | único destino `$HEAD_SHA` | passou; vermelho na base |
| Fixações 1 a 5 e 9 (uma escrita, sem checkout, entrada por `env`, contextos, estados, ci/catraca sem escrita) | `test_1` a `test_5`, `test_9` | `statuses: write` só no job | passou; passam também na base (herdados, invariantes) |

`python3 -m unittest tests.test_espera_amarela`: 17 testes, OK (0,3 s).

## Vermelho antes do verde
```
vermelho: base=ae642996fbd3 head=41d4c80c1078 módulos=test_espera_amarela (restrito por --modulos)
revertidos à base: .github/workflows/espera.yml, changelog.d/v048-espera-nao-segura-maquina.md, docs/protecao-de-branch.md
contagem: não prova (passa na base)=7; prova (asserção)=9; prova (exceção)=1
```
saída 0. Os 7 que passam na base são fixações e a falha fechada que o PR preserva, não regra nova.

## Mutantes
As specs `v048-espera-amarela`, `-2` e `-3` somam 9 + 8 + 4 = 21 mutantes. Rodar as três juntas é recusado (`id de mutante repetido entre as specs: E9`, A1); rodei uma por vez, com `--processos 4`:
```
v048-espera-amarela.json   rev=41d4c80c1078  E1..E9 todos morreu    (rc 0)
v048-espera-amarela-2.json rev=41d4c80c1078  E9..E16 todos morreu   (rc 0)
v048-espera-amarela-3.json rev=41d4c80c1078  E17..E20 todos morreu  (rc 0)
```
21 de 21 morreram, nenhum sobrevivente. A spec nova `v048-espera-nao-segura-maquina.json` (5 mutantes, um por guarda nova: sono, gatilho, teto, matriz, run não verde):
```
forge-mutante: pedido=v048-espera-nao-segura-maquina rev=41d4c80c1078
M1 a M5 · morreu (5 de 5)
```
Conferi a lista contra o diff: cada linha de guarda mudada do `espera.yml` (gatilho, `if`, concorrência, teto, `HEAD_SHA`, `CONCLUSAO`) tem mutante ou fixação de texto exato.

## Casos de borda
- **Run cancelado:** o job de espera verde ainda grava `pending`; sem esse job, conclusão diferente de `success` sai com 0 sem gravar (testes acima, `cancelled` e `timed_out`).
- **Run de push na develop:** o `if` exige `workflow_run.event == 'pull_request'`, então o `push` não dispara job (fixação `test_7`, por texto). Os jobs `push na develop` aparecem como skipping no CI.
- **PR de fork:** o `if` compara `head_repository.full_name` com o repositório; fork não grava (também por texto; não há como exercitar o `if` do Actions fora do GitHub).
- **Reexecução:** o grupo é por `head_sha` e nome do fluxo, sem cancelar; o `jobs` do run devolve a última tentativa, e a leitura do `pending` antigo decide `success` sem duplicar POST. Coberto pelo teste do fim da espera (estado atual `nenhum`, `success`, `failure` não gravam).
- **Catraca por rótulo ou edição:** o `catraca.yml` dispara por `pull_request` (`opened`, `synchronize`, `reopened`, `labeled`, `unlabeled`, `edited`), então o `workflow_run.event` é `pull_request` e o filtro vale.
- **Efeito ao vivo ainda não observável:** o `workflow_run` só lê o arquivo da `main`. Até a release o amarelo não aparece e a espera volta a ser só o check exigido ausente. O pedido registra a limitação no cabeçalho do workflow e em `docs/protecao-de-branch.md`, e nenhum veredito muda. A prova ponta a ponta fica para depois da release.

## Achados
- A1 (recomendado) tests/mutantes/v048-espera-amarela-2.json:5 · o id E9 repete o da spec 1 e `forge-mutante` recusa as três specs numa só rodada (R-QA pede todas numa rodada); renumere o id E9 da spec -2 em outro PR. Existia na develop.
