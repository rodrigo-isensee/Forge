---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f
parecer: reprovado
escopo: incremental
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

# Volta 1 (E14.488): delta do 6d3fdc2a até cfad452c (Revisar-sha 3c0992b5; de 3c0992b a cfad452 só muda o doc de tempos do CI)
- ci: 3c0992b518c983e0fbd7058b1f60a35f18b0ae13 verde
O run 46289138348 do 3c0992b5 (CI e Catraca) concluiu success, com as 5 partes, teto de pulados e verificações verdes; o do descendente cfad452c (run 46292046920) também. O head atual 97857945 tem CI em curso e não é o revisado.

Reprovado por A2: as duas specs de mutantes não rodam juntas. O A1 do 1º parecer (sem_manutencao) está corrigido: `python3 -m unittest tests.test_ambiente_git.LeituraEstatica tests.test_ci_workflow`, 19 testes OK.

## Achados
- A2 (bloqueante) tests/mutantes/v048-ci-sem-repetir-2.json:1 · mesmo pedido em duas specs exige id único no conjunto; os ids M1-M13 repetem os da spec 1 e `bin/forge-mutante spec1 spec2` recusa ("id de mutante repetido"), sem rodar. Renumere a spec 2 (M15-M27).

## Delta → teste → resultado
| Mudança | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 exclusão estreita (só .md direto, sem `_`, não citado em tests/) | test_so_parecer_de_classe_reaproveita_e_a_consulta_confere; test_qualquer_outro_caminho_roda_a_suite_inteira | subpasta, `_modelo`, citado, código | passou; mutantes da spec 1 (M1-M14) mortos |
| A2 base pelo artefato base-<BASE_SHA>-<tentativa> | test_o_envio_grava_a_base_que_testou; test_o_run_anterior_precisa_servir | base diferente, artefato expirado | passou |
| A3 sem_manutencao | tests.test_ambiente_git.LeituraEstatica | ponto único de git | passou |
| A4 filtros em scripts/ci-reaproveita.py, gh falso confere a consulta | test_o_run_mais_novo_vale_e_a_resposta_estranha_nao; test_cada_guarda_do_envio_derruba_a_prova | resposta vazia ou estranha | passou; mutantes da spec 2 (M4-M13) mortos |

Vermelho (`bin/forge-testes --vermelho origin/develop --modulos tests.test_ci_workflow`, rc 0): `vermelho: base=6cf0da5065a7 head=97857945287b`; os 8 testes de ReaproveitaSoDeEnvioSoDeParecer saem `H=ok · B=erro · prova (API ausente)` (a base não tem o script nem o passo); contagem: prova (API ausente)=8.

Mutação, em série: spec 1 (`bin/forge-mutante tests/mutantes/v048-ci-sem-repetir.json`, rev=97857945287b) M1-M14 morreram; spec 2 (`...-2.json`) M1-M13 morreram; 27 mortos, 0 sobrevivente, nenhum equivalente. Juntas, recusadas (A2). `--cobertura --base 6cf0da50...`: ci.yml `não coberto` (a ferramenta só cobre Python; a lista cobre cada guarda do trecho novo); as 3 linhas Python de scripts/ci-reaproveita.py saem `coberta`.

## DEPOIS medido contra o run 46291091410 (73af0ffc, ANTES=3c0992b5)
Conferido por `gh run view` e `gh api`, e confere: duração 9,7 min (17:42:24 a 17:52:06); artefato `base-6cf0da50...-1` gravado e não expirado; os passos de teste das 5 partes `skipped` (reaproveito real) e o job de pulados rodou "Testes que leem docs (suíte reaproveitada...)"; partes de 6, 6, 7, 8 e 8 s; teto 22 s; árvore 11 s, passos 20 s, soma ~1 min; fila das 5 partes de 33 a 241 s; o ANTES (5,2 a 7,9 min) bate com a seção ANTES. Imprecisão menor: o texto diz que os 6 jobs da suíte esperaram de 33 a 241 s, mas o teto esperou 23 s; só as 5 partes vão de 33 a 241 s. O doc já traz a ressalva n = 1.

# Volta 2 (E14.503): delta do 3c0992b5 até 4f0860d7 (Revisar-sha)
- ci: 4f0860d7cde7e53f5e601f0ff3bbe12f5947c31f em curso (partes 1 a 5 do 3.12 e bateria 3.14 pendentes na leitura; sem verde)

Reprovado: a spec 1 de mutantes ficou velha com o `ci.yml` novo e as duas specs juntas saem rc 1. O A2 da volta 1 (ids repetidos) está corrigido: rodam juntas, M15 a M27 na spec 2. Os dois testes novos e o laço estão certos no comportamento.

## Achados
- A3 (bloqueante) .github/workflows/ci.yml:283 · a linha mudada invalidou o M8 da spec 1: o `de` ` || grep -rqF -- "$f" tests/; then` aparece 0 vezes no ci.yml novo (agora segue ` || grep ... "${f##*/}"`); sai `inválido` e a guarda de citado em tests/ fica sem mutante. Reescreva o trecho.
- A4 (bloqueante) .github/workflows/ci.yml:278 · a falha fechada da linha 280 deixou o M5 da spec 1 sobrevivente: sem o `git cat-file`, o `git diff` do commit ausente falha e a falha fechada do A5 cobre; é equivalente e precisa do campo `equivalente` com a justificativa (ou sai da spec).
- A5 (bloqueante) .github/workflows/ci.yml:280 · as guardas novas das linhas 280-283 (`|| so_parecer=false`, `[ "$so_parecer" = true ] || break`, grep pelo nome `${f##*/}`) não têm mutante; é um por linha de guarda mudada. Declare as que valem (Q2 mata) e as equivalentes com justificativa (Q1, Q3, Q4).

## Delta → teste → resultado
| Mudança | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 citado em tests/ só pelo nome do arquivo | test_arquivo_citado_so_pelo_nome_roda_a_suite | caminho montado por partes | passou; troca Q2 (sem o grep pelo nome) morre |
| A5 git diff que falha deixa so_parecer falso | test_git_diff_que_falha_deixa_a_prova_falsa | ANTES ausente, HEAD_SHA inexistente | passou; Q3 e Q4 sobrevivem (abaixo) |
| A2 spec 2 em M15 a M27 | forge-mutante com as duas specs | id único no conjunto | roda; M8 inválido, M5 sobrevive |
| doc de tempos 22 s para 23 s | n/a | n/a | confere com a leitura da volta 1 (o teto esperou 23 s) |

## Vermelho e mutação
`bin/forge-testes --vermelho origin/develop --modulos tests.test_ci_workflow`: `vermelho: base=6cf0da5065a7 head=4f0860d7cde7`; os 10 testes de ReaproveitaSoDeEnvioSoDeParecer saem `H=ok · B=erro · prova (API ausente)`, os dois novos entre eles; contagem: prova (API ausente)=10. `python3 -m unittest tests.test_ambiente_git.LeituraEstatica tests.test_ci_workflow`: 21 testes OK.

`bin/forge-mutante` das duas specs, `--processos 2` (rev=4f0860d7cde7): rc 1. M1-M4, M6, M7, M9-M14 e M15-M27 morreram; M5 sobreviveu; M8 inválido.

Trocas minhas, em spec fora do repositório, sobre as linhas novas (rc 1): Q2 (sem o grep pelo nome) morreu; Q1 (sem o grep pelo caminho inteiro) sobreviveu, equivalente, pois o nome está contido no caminho; Q3 (sem `|| so_parecer=false`) e Q4 (sem o `break`) sobreviveram: com `<<< "$lista"` a lista vazia vira uma linha vazia que reprova a regex, então a falha fechada do A5 é redundante com o here-string e o teste novo não a distingue. Defesa em profundidade, não bloqueio por si; declare como equivalentes com a justificativa.

## Revalidação
Corrigidos A3 a A5, reteste: `bin/forge-mutante` das duas specs juntas (rc 0, todos mortos ou equivalentes declarados) e o CI do head verde.
