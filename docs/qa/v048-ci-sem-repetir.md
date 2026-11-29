---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 6d3fdc2a07b4e528970586a62b48ef06ac3a5325
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-ci-sem-repetir (PR 1015, E14.405, 1ª rodada)

Parecer reprovado por um defeito provado: `tests/test_ci_workflow.py` quebra a guarda estática `tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico`. Reproduzido local no head e visto no CI (parte 3/5 do run 46271401940: `test_ci_workflow.py:49: self.env não é montado com sem_manutencao`). Não há linha `- ci:` verde: a parte 3/5 do head está vermelha, por isso este parecer não a grava.

## Achados
- A1 (bloqueante) tests/test_ci_workflow.py:49 · o git do helper usa env=self.env montado à mão; a guarda estática de test_ambiente_git exige o ponto único ambiente_git.sem_manutencao. Falha provada no CI (parte 3/5) e local; monte o env com sem_manutencao.

## Critério → teste → resultado
Sem especificação de UX; as obrigações são as do brief.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só árvore de código igual reaproveita (docs/reviews, qa, security, devops, pedidos fora) | test_so_parecer_descricao_e_pedido_reaproveitam; test_arvore_de_codigo_diferente_roda_a_suite_inteira | código, docs fora da lista, ci.yml, `_modelo` misturado | passou (M6, M7 morrem) |
| Qualquer dúvida roda a suíte inteira | test_cada_guarda_derruba_a_prova (11 trocas: evento, base, ação, fork, ANTES vazio/ausente, run vazio/injetado, verdes 0/5/7) | vazio, fora do limite | passou (M1-M4, M8, M9 morrem) |
| Prova já dada pelo script não consulta a API | test_prova_ja_dada_pelo_script_nao_consulta_o_envio_anterior | n/a | passou (M10 morre) |
| Passo novo roda as 4 classes que leem docs quando a suíte é reaproveitada | test_pulados_roda_os_testes_que_leem_docs_quando_a_suite_e_reaproveitada | n/a | passou (M11 morre) |
| Módulo novo respeita as guardas estáticas da suíte | tests.test_ambiente_git.LeituraEstatica | ponto único de git | FALHOU (A1) |

## Cenários e resultado real
Cópia de revisão: `/workspaces/.forge-contrib/.forge/wt/v048-ci-sem-repetir-qa-engineer`, em série.

Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos tests.test_ci_workflow`):
```
vermelho: base=6cf0da5065a7 head=6d3fdc2a07b4 módulos=test_ci_workflow (restrito por --modulos)
revertidos à base: .github/workflows/ci.yml, changelog.d/v048-ci-sem-repetir.md, docs/devops/ci-tempos.md
test_arvore_de_codigo_diferente_roda_a_suite_inteira · H=ok · B=ok · não prova (passa na base)
test_cada_guarda_derruba_a_prova · H=ok · B=ok · não prova (passa na base)
test_prova_ja_dada_pelo_script_nao_consulta_o_envio_anterior · H=ok · B=ok · não prova (passa na base)
test_pulados_roda_os_testes_que_leem_docs_quando_a_suite_e_reaproveitada · H=ok · B=erro · sem veredito
test_so_parecer_descricao_e_pedido_reaproveitam · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=1; sem veredito=1
```
Os 3 que passam na base são negativos (a base nunca reaproveita); a prova deles é a mutação abaixo. O de pulados cai na base por erro (passo ausente), que o veredito não conta; falha de fato sem a mudança.

Mutação (`bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json`, rc 0): M1-M4 e M6-M11 morreram; M5 equivalente, aceito: com o commit ausente do clone o `git diff --quiet` seguinte falha (rc 128) e a cadeia `&&` não prova; a guarda é redundante. `--cobertura --base 6cf0da50...` sai `não coberto: .github/workflows/ci.yml` (a ferramenta só cobre Python; a lista cobre cada guarda do trecho novo).

Consulta à API (o gh falso do teste não a exercita): os filtros jq de run e de jobs rodados contra a API real. O run de PR do head devolve 1 run do ci.yml com base.sha igual (seleção funciona) e, num run verde anterior (46269587808), a regex dos jobs conta 6 (5 partes e o teto de pulados); os nomes `suíte (push na develop...)` não entram.

CI do head (run 46271401940): bateria (pareceres), passos, verificações longas, 3.14 e partes 2, 4 e 5 verdes; parte 3/5 vermelha (A1); parte 1/5 sem conclusão na leitura. O run do descendente 389519b (só docs/security) está em curso; a regra depende de run verde anterior, então só reaproveita depois de um verde.

## Revalidação
Corrigido A1, reteste: `python3 -m unittest tests.test_ambiente_git.LeituraEstatica tests.test_ci_workflow` e o forge-mutante de novo (o commit de teste muda o módulo).
