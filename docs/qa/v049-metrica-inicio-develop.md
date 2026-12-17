---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: a652760660440012e54c57869965e12d2623aad7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-metrica-inicio-develop (E1.2601), PR 1564, revalidação da volta 1

Escopo: só o delta `a1411904..a6527606` (`bin/forge-contador`, `tests/test_forge_contador.py`, specs de mutantes `-2` e `-3`, `docs/kanban/metrica-inicio-develop.md`). Cópia própria `/root/.forge-contrib/wt/v049-metrica-inicio-develop-qa-engineer-2` no head `a6527606`. Offline, só git local (`R-CUSTO`).

- ci: a652760660440012e54c57869965e12d2623aad7 verde
`gh pr checks 1564` no head (runs 49942830833 e 49944297096, ambos com headSha `a6527606`): suíte 1 a 10 de 10 (3.12), instalação 3.14, mutação das 4 specs do diff, teto de pulados, bateria (pareceres, passos, verificações longas), catraca: todos `pass`; `skipping` só os de push na develop. Sem check pendente ou vermelho.

## Critério → teste → resultado
| Obrigação do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RAMO_FORA só reconhece release no fim do nome | `test_release_no_meio_do_nome_e_item`, `test_pr_de_homolog_main_e_release_nao_e_item` | `v049-release-0500b` e `release-0.49.5` fora; `v049-modelo-release-pre-requisitos` é item | passou; vermelho na base |
| Sonda S1 (PR 1375) | `test_release_no_meio_do_nome_e_item`; `bin/forge-contador --inicio --ref 9ea930c4` | release no meio do nome | passou; a ferramenta dá `#1375 321 min`, 1 item (antes do fix, o item sumia) |
| Data do autor ilegível no t0 sai não medido, sem traceback | `test_data_do_autor_ilegivel_nao_e_medido` | fuso `+2500` em commit cru | passou; vermelho na base (asserção) |
| Zero fragmentos logo depois da release não acusa divergência | `test_zero_fragmentos_logo_depois_da_release_nao_e_divergencia`, `test_fragmentos_iguais_aos_itens_sem_divergencia`, `test_janela_pela_marca_fora_da_linha_e_divergencia_de_fragmentos` | 0 fragmentos; divergência real ainda acusada | passou |
| Achado A1 do QA anterior (0 fragmentos) | mesmo teste acima | n/a | fechado |

## Provas
- Módulo: `python3 -m unittest tests.test_forge_contador`, `Ran 73 tests ... OK`.
- Vermelho, `bin/forge-testes --vermelho a1411904 --modulos test_forge_contador`: `vermelho: base=a1411904e50b head=a65276066044 módulos=test_forge_contador (restrito por --modulos)`; `contagem: não prova (passa na base)=70; prova (asserção)=3`; os 3 são os testes novos do delta (entre eles `test_data_do_autor_ilegivel_nao_e_medido`, `H=ok · B=falha`). Nenhum cai no HEAD.
- Mutação: tentei `bin/forge-mutante --base a1411904` nas specs `-2` e `-3` (3 mutantes novos, um para cada linha de guarda mudada no delta, mais os realinhados); a máquina estava acima do teto de carga (`load1/nproc 1.00`) e nada rodou ("sem veredito" local). A mutação vale pelo CI do mesmo head: os checks `mutação (specs do diff)` das specs `-2` e `-3` e `v049-metrica-inicio-develop` saem `pass` no `a6527606` (rodada grande no CI, como pediu o brief). Lista conferida contra o diff: as três linhas de guarda mudadas (`RAMO_FORA`, `except ValueError`, `if frag and ...`) têm mutante declarado.
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: `Ran 2 tests ... OK`.
- Sem UX, API nem acessibilidade; sem E2E, a janela de carga não se aplica.

## Bugs
Nenhum.

## Veredito
Aprovado em a6527606: os três pontos da volta 1 estão corrigidos e cobertos por teste que falha na base. O achado A1 do parecer anterior fica fechado; o A2 (sha da seção 3 do documento) segue como cartão recomendado depois do merge.
