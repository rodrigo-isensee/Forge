---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-clone-recem
commit: acaf095a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 (PR 1378, E1.1263)

Escopo: diff `96a99532..acaf095a`. O vigia de `hooks/_comum.py`, ao vencer o prazo de 3 s com a CPU dos git filhos (`os.times`) em pelo menos metade da parede, rearma uma vez até o teto de 7,5 s. Afrouxa o prazo de uma trava (título com a marca `afrouxa-regra`, `R-REVIEW`). Passada única (`R-QA`), classe N; gatilho de segurança tratado no parecer de segurança do mesmo head (`R-SEGURANCA`).

- ci: acaf095ae55ccc504894678fc81ad69fab04b40c verde
- CI do head: run 48463405070 ( `status=completed conclusion=success`, `headSha=acaf095a`, lido com `gh run view`). O run de cd71712d (só pareceres) está em curso e não muda o código.

## Critério → teste → resultado
O pedido não traz `CA-n`; as obrigações são as do brief (E1.1263).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| git frio que trabalha decide sem recusa por prazo | `PrazoDoGitFrio.test_git_frio_que_trabalha_decide_sem_recusa_por_prazo` | CPU dos filhos acima do limiar | passou; vermelho na base |
| limiar de metade da parede | `PrazoDoGitFrio.test_limiar_metade_da_parede` | logo abaixo e logo acima de 50% | passou; vermelho na base |
| o que não acaba recusa no teto | `PrazoDoGitFrio.test_ataque_prazo_maior_nao_vira_brecha_o_estouro_recusa_no_teto` | teto de 7,5 s | passou; vermelho na base |
| o teto não some | `PrazoDoGitFrio.test_ataque_o_teto_nao_some` | rearme uma vez só | passou; vermelho na base |
| dado forjável (marca, mtime, variável de ambiente) recusa em 3 s | `PrazoDoGitFrio.test_ataque_dado_forjavel_nao_alonga` | forja | passou nos dois (forja segue recusando) |
| CPU do próprio hook recusa em 3 s | `PrazoDoGitFrio.test_ataque_cpu_do_proprio_hook_nao_alonga` | git parado, CPU própria | passou nos dois |
| CPU de antes do `executar` não conta | `PrazoDoGitFrio.test_ataque_a_cpu_de_antes_do_executar_nao_alonga` | partida do `executar` | passou nos dois |
| regressão do prazo sob carga e do registro | demais 42 testes de `tests.test_pr_hook_prazo` | n/a | passaram |

## Provas
- `python3 -m unittest tests.test_pr_hook_prazo` em acaf095a: `Ran 46 tests ... OK` (33 s).
- Vermelho antes do verde, rodado por mim: `bin/forge-testes --vermelho 96a99532 --modulos test_pr_hook_prazo` em acaf095a. Saída: `contagem: não prova (passa na base)=42; prova (asserção)=4`, rc=0. Os 4 que provam (H=ok, B=falha): `test_ataque_o_teto_nao_some`, `test_ataque_prazo_maior_nao_vira_brecha_o_estouro_recusa_no_teto`, `test_git_frio_que_trabalha_decide_sem_recusa_por_prazo`, `test_limiar_metade_da_parede`. Os 3 de forja (`dado_forjavel`, `cpu_do_proprio_hook`, `cpu_de_antes_do_executar`) saem H=ok, B=ok: são guardas que já recusavam e continuam recusando, como o brief pede.
- Mutação, rodada fora do sandbox no head acaf095a, por comando autorizado pelo dono (não rerrodada aqui; o `forge-mutante` não roda no sandbox):
  - `/root/.forge-contrib/mutante-1378-a.log` (spec `v049-hook-prazo-clone-recem`, `rev=acaf095ae55c`): M1 a M8 `morreu` (hooks/_comum.py:3087, 3089, 3090, 2968, 3100), `rc=0`.
  - `/root/.forge-contrib/mutante-1378-b.log` (spec `v0481-prazo-forge`, só `M19`, `rev=acaf095ae55c`): `M19 · morreu · hooks/_comum.py:3100`, `rc=0`.
- `bin/forge-mutante --cobertura --base 96a99532` rodou no sandbox, rc=0: `spec editada · tests/mutantes/v0481-prazo-forge-3.json` e `coberta · hooks/_comum.py:3087 · ...:M1, M2, M3, M7 · declarado, não provado`. A condição mudada em 3087 tem mutantes declarados, e o "não provado" desta checagem é coberto pelos logs acima. Nenhuma linha de guarda mudada sem mutante.
- Janela de carga: a prova de mutação foi rodada fora do sandbox e o log não registra `cpu.pressure`; a carga não foi medida. Os testes do prazo usam relógio falso (`PrazoDoGitFrio`), sem depender da carga; anoto a lacuna da janela só para a mutação.
