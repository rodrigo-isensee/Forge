---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-250-commits
commit: a4d79f8976d4226bc0e60ccab84d5a544dd1d20f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1454 (Publicações do PR com 250 commits ou mais), revalidação da volta 1, E1.2130

Escopo incremental: o delta de b394e8cb (head revisado na 1.ª rodada) a a4d79f89: `.github/workflows/ci.yml` (só o comentário A6, linha 722), `tests/test_ci_workflow.py` e `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`. Classe C (`R-QA`, passada única).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Volta A1 do review: git de teste com ambiente limpo (ponto único de git) | `env_git` em `pr_grande` e no checkout de `test_e1965_ataque_git_que_falha_derruba`; `tests.test_ambiente_git` (leitura estática) | git sem `env=` | passou |
| Volta A2: PA-M1 e PA-M2 realinhados a `-ge 250 ]` | spec em `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`; `tests.test_forge_mutante` (confere todas as specs) | trecho `de` que não existe no ci.yml | passou |
| Volta A3: um mutante por guarda 706 a 709 | PA-M5 (707), PA-M6 (708), PA-M7, PA-M8, PA-M9 (709); `forge-mutante --cobertura --base a516d1ea` lista as 7 linhas de guarda como cobertas | guarda de controle sem mutante | passou |
| Lista do git de 295 commits passa (API trunca em 250) | `test_e1965_pr_com_295_commits_le_a_lista_inteira_do_git_e_passa` | 250 (truncamento) e 295 | passou, vermelho provado |
| `rev-list` que falha cai na guarda da lista | `test_e1965_ataque_rev_list_que_falha_derruba_com_a_mensagem_da_lista` | git que sai com 1 | passou, vermelho provado |
| Git com 240 commits contra 250 da API; acima de 1000; head diferente do 2.º pai; sem repositório | `test_e1965_ataque_git_com_menos_commits_que_a_api_derruba` (agora com 250 na API, 100+100+50), `..._lista_do_git_acima_do_teto_...`, `..._head_diferente_do_segundo_pai_...`, `..._sem_repositorio_git_...` | 249/250, 1000/1001 | passou |
| A4 (recomendado do review): comentário A6 diz o teto 1000 e o risco de rate limit | leitura de ci.yml:722 | comentário velho | passou |

## Provas
- Testes locais, head a4d79f89 (módulos que o diff alcança): `python3 -m unittest tests.test_ci_workflow tests.test_ambiente_git tests.test_forge_mutante` → `Ran 298 tests in 217.819s · OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-catraca-publicacoes-ci-a1.json` → `pedido=v049 rev=a4d79f8976d4` e PA-M1 a PA-M9 todos `morreu` (ci.yml:706, 706, 711, 711, 707, 708, 709, 709, 709); nenhum sobrevivente, nenhum sem veredito. Nota: rodada sem `--base`, completa, porque a 1.ª rodada de QA do pedido neste PR não existia.
- Vermelho: `bin/forge-testes --vermelho a516d1eac3fcf0b31920be00b2ff52b142a59139 --modulos test_ci_workflow` → `vermelho: [1/1] test_ci_workflow H 50.0 s, B 29.0 s`; contagem `não prova (passa na base)=45; prova (asserção)=2` (as duas: `test_e1965_pr_com_295_commits_...` e `test_e1965_ataque_rev_list_que_falha_...`); nenhum teste cai no head. Os testes de ataque "passa na base" são de falha fechada, que a base já cumpria por outro caminho; cada um é morto por um mutante acima.
- Janela de carga: o `forge-mutante` recusou a 1.ª tentativa (`load1/nproc 1.00`, teto 0.75) e rodou na 2.ª (`load1/nproc 0.00`); `cpu.stat` do cgroup no fim: `usage_usec 2632716152`. Sem teste de velocidade ou E2E neste delta, a janela não decide o veredito.

## Estado do CI (pendente, não aprovado por mim)
- `ci: ausente`. O PR 1454 está `CONFLICTING`/`DIRTY` contra a `develop` (`b7dd7169`, que não é ancestral do head): o GitHub não dispara o CI de `pull_request`, e `gh run list` só tem runs do `50744dd6` (CI vermelho, o do review da 1.ª rodada). Portanto não há check-run `bateria` do head; não cito `.verde` local (I5). O brief dá a junção da `origin/develop` como feita; no head ela não está.
- Para o merge: juntar a `develop` à branch (conflito dito só no arquivo de parecer), enviar, e o CI do novo head decide. A junção não toca `ci.yml` nem os testes deste delta; se tocar, o QA retesta o que o `forge-check parecer delta` listar.
