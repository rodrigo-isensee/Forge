---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: d0727d1b1cce7b151ed276c83df564230b781359
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 forge-abrir-pr (O2-ABRIR-PR-UNICO, PR1, classe C, E14.167, 1ª rodada)

`bin/forge-abrir-pr` confere `forge-mutante --conferir` e a catraca (regras e pr-texto) e só então cria o PR em rascunho; com falta sai 1 sem chamar o gh. Os 6 testes e os 8 mutantes do autor passam; reprovado por um mutante que sobrevive (A1) e pelo CI do head, que não existe (A2).

- ci: não cumprido. `gh pr checks melhoria/v048-abrir-pr` devolve "no pull requests found"; o CI só roda no PR (A2).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Tudo verde cria o PR sempre em rascunho | `test_tudo_verde_cria_o_pr_sempre_em_rascunho` (argv exato do gh) | `--draft` presente | passa; mutante Q1 (tira `--draft`) morre |
| Spec de mutante desatualizada barra o gh | `test_spec_de_mutante_desatualizada_...` | trecho `de` com 0 ocorrências | passa |
| Corpo sem "Como medir" barra (catraca pr-texto) | `test_corpo_sem_como_medir_...` | seção vazia | passa; Q2 morre |
| Catraca regras vermelha barra | `test_catraca_regras_vermelha_...` | custo em `bin/` | passa; Q3 morre |
| gh que falha sai 1 | `test_gh_que_falha_sai_1` | rc do gh | passa |
| Entrada inválida sai 2 sem gh | `test_entrada_invalida_sai_2_sem_gh` | pedido, base, corpo, HEAD solto | passa |
| gh falso não esconde chamada real | `GH_FALSO` na frente do PATH, log em `GH_LOG` | PATH controlado | conferido: toda chamada fica no log; nada chega ao gh real |

## Execução
- `python3 -m unittest tests.test_forge_abrir_pr` · Ran 6 tests, OK.
- `bin/forge-testes --vermelho c6edfe25… --modulos tests.test_forge_abrir_pr` · `vermelho: base=c6edfe252eb2 head=d0727d1b1cce`; os 6 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=6`.
- `bin/forge-mutante tests/mutantes/v048-abrir-pr.json` · `rev=d0727d1b1cce`; M1 a M8 `morreu` (por asserção, sem erro de carga). `--cobertura --base c6edfe25…` lista as condições mudadas como cobertas.
- Mutantes meus (spec fora do repositório, 4): Q1 `--draft` removido, Q2 sem o modo pr-texto, Q3 sem o modo regras: `morreu`. Q4 remove `os.environ.pop("GITHUB_TOKEN", None)` (linha 80): `sobreviveu`.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:80 · A linha `os.environ.pop("GITHUB_TOKEN", None)` é guarda (a catraca roda sem API) e não tem mutante nem teste: removida, os 6 testes passam (Q4 sobreviveu). Declarar o mutante e afirmar a ausência do token (GITHUB_TOKEN no env do teste, catraca sem consulta).
- A2 (bloqueante) melhoria/v048-abrir-pr · Sem PR e sem CI do head d0727d1b; review e QA não aprovam sem ele. O tech-lead abre o PR em rascunho.
