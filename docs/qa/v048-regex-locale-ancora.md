---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-regex-locale-ancora
commit: 8940576938644108ae19af31ea8dde19a5716633
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 REGEX-LOCALE-ANCORA (E14.84), #980, 1ª rodada completa

Classe C, sem UX. Diff `8c29c299..89405769`: `tests/apoio_locale.py` (novo), `tests/test_pre_push_trava.py` (importa a expressão, +3 testes), `tests/mutantes/v048-regex-locale-ancora.json`, fragmento de changelog. Nenhum código de produção muda.

- ci: 8940576938644108ae19af31ea8dde19a5716633 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O aviso inteiro do bash sai da medida | `AvisoDeLocale.test_tira_o_aviso_do_bash_inteiro` | programa curto (`bash`) e caminho longo da cópia | passou |
| Linha do hook que imita o aviso no meio fica | `AvisoDeLocale.test_linha_do_hook_que_imita_o_aviso_no_meio_fica` | âncora de começo de linha | passou; cai com a expressão antiga |
| Linha sem o formato inteiro (`LC_X: cannot change locale (`) fica | `AvisoDeLocale.test_linha_sem_o_formato_inteiro_do_aviso_fica` | formato inteiro | passou; cai com a expressão antiga |

## Cenários e resultado real
- Arquivo de apoio necessário: sim. O `bin/forge-mutante` só muta `test_*.py` que outro teste importa como helper; a expressão dentro de `test_pre_push_trava.py` não seria mutável pela spec. Movê-la para `tests/apoio_locale.py` é o que permite os 2 mutantes. `import re` segue usado em `test_pre_push_trava.py:890`.
- Vermelho (`bin/forge-testes --vermelho 8c29c29930bd5f33f9d9435793366de8cfdac058 --modulos test_pre_push_trava`): `vermelho: base=8c29c29930bd head=894057693864`; `revertidos à base: changelog.d/v048-regex-locale-ancora.md, tests/apoio_locale.py`; os 3 novos saem `prova (API ausente)` (a base não tem o módulo), `contagem: ... prova (API ausente)=3`. Como isso é só ausência de import, rodei à mão os 3 testes com a expressão antiga (`^.*: line \d+: warning: setlocale: .*\n?`): `test_linha_do_hook_que_imita_o_aviso_no_meio_fica` FAIL, `test_linha_sem_o_formato_inteiro_do_aviso_fica` FAIL, `test_tira_o_aviso_do_bash_inteiro` ok (esperado, caminho feliz). 2 de 3 vermelhos, como o brief afirma. Com a expressão nova: 3 ok.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-regex-locale-ancora.json`): `forge-mutante: pedido=v048 rev=894057693864 spec=04c9a557...`; `RLA-M1 · morreu · tests/apoio_locale.py:10`; `RLA-M2 · morreu · tests/apoio_locale.py:10`. Nenhum sobrevivente. A expressão é uma linha, e as 2 condições dela (âncora `\S+` e formato `LC_[A-Z_]+: cannot change locale \(`) têm um mutante cada.
- CI (`gh pr checks 980`, head `89405769` confirmado por `gh pr view`): verdes as 5 partes da suíte (3.12), teto de pulados, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, instalação, árvore já provada, e também `bateria`, `bateria (pareceres)`, `catraca` e `catraca (conferência)`.

## Parecer
Aprovado. Os 3 testes respondem à obrigação do pedido, 2 caem com a expressão antiga, os 2 mutantes morrem e o CI do head está verde.
