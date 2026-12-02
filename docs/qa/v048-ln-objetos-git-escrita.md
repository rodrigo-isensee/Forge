---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: a9dd249d1e27dac0570615bde862d09b873a3e7f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-ln-objetos-git-escrita (E14.1241, PR 1124, revalidação da volta 1)

- ci: a9dd249d1e27dac0570615bde862d09b873a3e7f verde

`gh pr checks 1124` no head a9dd249d (run 46781992632): suíte 1 a 10 de 10 (python 3.12), teto de pulados, instalação e python 3.14, verificações longas, passos, pareceres e árvore já provada, todos pass. Só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, como esperado.

Escopo: delta 80a81f6f..a9dd249d no domínio do QA (`forge-check parecer delta`): `hooks/conformidade.py`, `tests/test_doutor_objetos_vazios.py`, `tests/mutantes/v048-ln-objetos-git-escrita{,-2,-3,-4}.json`, `tests/apoio_volta_unica.py`, `tests/test_hooks_volta_lancador.py`, `tests/provas/v0479-corpus-custo.md`.

## Revalidação do achado anterior
| Achado | Estado | Prova |
|---|---|---|
| A1 (recomendado) `cd "$(git rev-parse --git-dir)" && ln objects/…` livre | fechado | `pasta_do_cd` e `pasta_do_lancador` (cd, pushd, `env -C`, `env --chdir`) levam ao `.git`; teste `test_link_depois_do_cd_para_o_git_recusa` (10 formas de troca, controles livres: `cat HEAD`, `cd .. && touch`, `cd "$(echo docs)"`, `env -C .git true && touch h`); mutantes M17 a M27 |

## Obrigações do delta → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| cp com prefixo longo (`--l`, `--lin`, `--sy`, `--sym`, `--symbolic-lin`) para `.git/objects`, direto e pelo rev-parse; `--s` ambíguo e `cp --lin x h` livres; prova da suíte por curinga | `test_cp_com_prefixo_da_opcao_longa_recusa` | prefixo mínimo sem ambiguidade; origem fora do `.git` | passou |
| `rsync --link-dest` no `.git` (`=`/espaço, relativo ao destino, variável, crase, curinga, symlink para `.git`); `--compare-dest` e pasta comum livres | `test_rsync_link_dest_no_git_recusa` | relativo ao destino; opaco falha fechado | passou |
| `link "a", "b"` sem parêntese (perl, ruby, `os.link (`); `print("link")` e origem comum livres | `test_link_sem_parentese_no_interpretador_recusa` | palavra `link` em texto | passou |
| cd/pushd/env -C ao `.git` e caminho relativo depois | `test_link_depois_do_cd_para_o_git_recusa` | cd opaco que cita o dir do git | passou |

Módulo `tests.test_doutor_objetos_vazios` rodado local: `Ran 22 tests ... OK`. A suíte inteira vale pelo CI acima (sem rerrodar).

## Mutantes (M1 a M27)
`bin/forge-mutante tests/mutantes/v048-ln-objetos-git-escrita.json … -2 … -3 … -4 --processos 4` (rev=a9dd249d1e27): os 27 saíram `morreu` (M1 a M27, sem sobrevivente nem sem veredito). Trechos:
```
M1 · morreu · hooks/conformidade.py:2184
M2 · morreu · hooks/conformidade.py:133
M3 · morreu · hooks/conformidade.py:138
M4 · morreu · hooks/conformidade.py:2788
...
M24 · morreu · hooks/conformidade.py:2776
M25 · morreu · hooks/conformidade.py:2718
M26 · morreu · hooks/conformidade.py:2716
M27 · morreu · hooks/conformidade.py:2649
```
`bin/forge-mutante --cobertura --base bac0f029…`: toda condição mudada `coberta` ou `isenta` com justificativa (2716 e 2676 são atalho de custo, equivalentes; aceito). Nenhuma sem mutante.

## Sondas fora da lista (hook conformidade, rc 2 em todas)
`cd "$(git rev-parse --git-dir)" && cp --li objects/ab/cd h`; `rsync -a --link-dest=/…/.git/objects/ab x/ y/`; `perl -e 'link ".git/objects/ab/x","h"'`; `cd "$(git rev-parse --git-dir)"/objects && ln ab/x ../../h`; `env -C "$(git rev-parse --git-dir)" ln objects/ab/x ../h`; `cd .git/objects && ln ab/x ../../h`; `File.link(…)` ruby. Sem furo novo.

Vermelho antes do verde: os testes novos deste delta caem sem a regra (mutantes M1 a M27 provam por teste); o vermelho do módulo contra a base está no parecer da 1ª rodada e segue válido.
