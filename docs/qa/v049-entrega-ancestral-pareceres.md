---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-ancestral-pareceres
commit: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 · ENTREGA-REVALIDACAO-HEAD-DE-PARECER (PR 1262, E1.580)

- ci: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7 verde

`gh pr checks 1262` no head f32fa400 (headRefOid conferido): todos os checks passam (suíte 1 a 10/10, instalação, árvore já provada, teto de pulados, `bateria (pareceres)`); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, os que esperam este parecer e o rótulo. A suíte completa e a mutação ficam no CI; nenhum mutante rodou nesta máquina.

## Revalidação da volta 1 (delta 8fa4bb7a..f32fa400, escopo incremental)
Delta: guarda nova em `linhas_de_entrega` (`sobre_o_codigo` some do M2 se o papel é autor da volta ou não há autor lido, salvo o parecer trazido), o teste `test_parecer_do_papel_autor_da_volta_segue_fora` e as specs de mutantes (`M1` troca a guarda por `if False`, `M2` tira `or sobre_o_codigo`; o `de` do mutante antigo acompanhou a linha). Fora disso (parecer de segurança, `forge-check parecer delta`) nada se relê.

Vermelho, `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 8fa4bb7a --modulos test_entrega_ancestral_pareceres`:
```
tests.test_entrega_ancestral_pareceres.EntregaDoCodigo.test_parecer_do_papel_autor_da_volta_segue_fora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (asserção)=1
```
O teste novo (S1) cai sem a guarda (base 8fa4bb7a) e passa com ela; os outros 14 são as guardas já vistas, que seguem verdes.

Afetados no head: `FORGE_SUITE_PROCS=1 bin/forge-testes tests/test_entrega_ancestral_pareceres.py tests/test_selo_e_entrega.py tests/test_forge_check_entrega.py`: `Ran 242 tests in 313.221s (1 processos, afetados) OK`.

Cobertura das linhas mudadas: o ramo que zera `sobre_o_codigo` tem o teste novo; o ramo de passagem (papel fora dos autores, parecer sobre o código) segue em `test_so_pareceres_depois_de_x_grava_a_conferida`.

## Achados
- A2 (recomendado) bin/forge-check:4213 · `not autores()` (falha fechada, sem autor lido) e `not parecer_trazido(...)` não têm teste próprio: o teste novo usa um brief de tech-lead, com autor lido. Cartão com um caso sem autor; a mutação roda no CI.
- A1 (recomendado) bin/forge-check:3943 · `len(pais) != 1` (commit de merge entre os pareceres) não tem teste próprio: nenhum caso cria merge; `not nomes` já recusa o merge sem diff, então a guarda é só redundante. Vira cartão com um teste de merge.

## Escopo do diff (base d2dd4dd2, 5 arquivos)
- `bin/forge-check`: duas funções novas (`so_pareceres_depois`, `parecer_sobre_o_codigo`) e dois pontos de chamada (`linhas_de_entrega` e `cmd_entrega_conferir`, este só fora da etapa `codigo`); nada mais mudou.
- `bin/forge-testes`: só o nome do módulo novo na lista `FORGE_CHECK`.
- `tests/test_entrega_ancestral_pareceres.py`, `tests/mutantes/v049-entrega-ancestral-pareceres.json` (8 mutantes + 1 equivalente justificado), `changelog.d/...`.

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos test_entrega_ancestral_pareceres` (saída 0):
```
vermelho: base=d2dd4dd2aa75 head=87409a672c88 módulos=test_entrega_ancestral_pareceres (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-entrega-ancestral-pareceres.md
contagem: não prova (passa na base)=9; prova (asserção)=5
```
Provam (caem com o `bin/forge-check` da base, passam no head): `test_so_pareceres_depois_de_x_grava_a_conferida`, `test_dois_portoes_em_commits_separados`, `test_brief_de_codigo_com_revisar_sha_nao_encurta_o_intervalo`, `test_review_conta_de_x`, `test_qa_com_o_review_em_cima_conta_de_x`. Os 9 que passam na base são as guardas negativas (código depois de X, commit misto, subpasta, parecer tocado pelo autor, commit fora da branch, sem brief selado, `commit:` que não é X, portão sem parecer no head): provam que o conserto não afrouxou, e ficam como bordas.

## Testes afetados no head
`FORGE_SUITE_PROCS=1 bin/forge-testes tests/test_entrega_ancestral_pareceres.py tests/test_selo_e_entrega.py tests/test_forge_check_entrega.py`: `Ran 241 tests ... OK` (afetados, 1 processo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só pareceres depois de X: a conferida do head grava | `test_so_pareceres_depois_de_x_grava_a_conferida`, `test_dois_portoes_em_commits_separados` | vários commits de parecer em `X..head` | passou (vermelho na base) |
| Código depois dos pareceres segue fora | `test_codigo_depois_dos_pareceres_segue_fora` | primeiro commit não-parecer interrompe | passou |
| Commit misto, subpasta, parecer tocado pelo autor | `test_commit_misto_...`, `test_parecer_em_subpasta_...`, `test_parecer_tocado_pelo_autor_...` | `na_raiz`, `base_sha..X` | passou |
| `commit:` fora da branch ou diferente de X; sem brief selado | `test_parecer_sobre_commit_fora_da_branch_...`, `test_parecer_sobre_commit_que_nao_e_x_...`, `test_parecer_sem_brief_selado_...` | campo inválido, não ancestral, sem âncora | passou |
| Etapa `codigo` não encurta o intervalo | `test_brief_de_codigo_com_revisar_sha_nao_encurta_o_intervalo` | `ETAPAS_DE_PARECER` | passou (vermelho na base) |
| Entrega de portão conta de X (review; QA com review em cima) | `test_review_conta_de_x`, `test_qa_com_o_review_em_cima_conta_de_x` | intervalo começa em X | passou (vermelho na base) |
| Portão com código depois de X ou sem parecer no head volta ao Base-sha | `test_codigo_depois_de_x_conta_do_base_sha`, `test_portao_sem_parecer_no_head_conta_do_base_sha` | `so_pareceres_depois` falso | passou |

Linhas mudadas: toda ramificação de `so_pareceres_depois` e `parecer_sobre_o_codigo` tem teste, menos o merge entre pareceres (A1). Segurança e acessibilidade: não se aplicam (sem gatilho, sem tela).
