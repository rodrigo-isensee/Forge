---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-attr-source
commit: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-abrir-pr-attr-source (E1.1388, PR 1386)

- ci: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929 verde

Diff `261ce0da..b49ac1fd`: `conferir_conflito` em `bin/forge-abrir-pr` roda o `merge-tree` com `--attr-source=<árvore vazia>`; dois testes novos em `ConflitoComABase`; spec do mutante AS1; fragmento do changelog. Os checks do `b49ac1fd` estão todos verdes (fora `bateria`, `catraca` e `bateria (pareceres)`, que esperam o parecer); o descendente `d55d5b3d` só soma docs/reviews e docs/security. Sem suíte nem mutação rodadas à mão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1377: `merge=union` da branch não esconde o conflito (rc 1, `conflito com develop: c.txt`, sem `gh`) | `ConflitoComABase.test_merge_union_da_branch_nao_esconde_o_conflito` | atributo de mescla vindo da branch | passou; cai na base (H=ok, B=falha) |
| Controle: a opção não inventa conflito (base andou, sem conflito, abre o rascunho, 1 chamada ao `gh`) | `ConflitoComABase.test_merge_union_sem_conflito_abre_o_rascunho` | n/a | passou (passa na base, como controle) |
| Regressão do portão: conflito, `--end-of-options`, git que falha, nomes cortados em 5 | demais 8 testes de `ConflitoComABase` | argv do merge-tree, falha do git | passaram |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase`: `Ran 10 tests ... OK`.
- Vermelho antes do verde, `forge-testes --vermelho 261ce0da1f648e0b506a8b01873b46e476ecdf30 --modulos test_forge_abrir_pr`:
  - `vermelho: base=261ce0da1f64 head=b49ac1fdab7e módulos=test_forge_abrir_pr (restrito por --modulos)`
  - `tests.test_forge_abrir_pr.ConflitoComABase.test_merge_union_da_branch_nao_esconde_o_conflito · H=ok · B=falha · prova (asserção)`
  - `contagem: não prova (passa na base)=47; prova (asserção)=1`
- Mutação oficial do Controlador (`/root/.forge-contrib/mutante-1386.log`, rev `b49ac1fdab7e`): `AS1 · morreu · bin/forge-abrir-pr:113`. Uma linha de guarda mudada no diff, um mutante declarado: cobertura completa.
- Bordas: repositório sha256 coberto porque a árvore vazia vem de `git hash-object` na raiz (`bin/forge-abrir-pr:112`); falha do `hash-object` cai no ramo de falta sem afirmar conflito, coberto por `test_merge_tree_que_falha_nao_vira_conflito_e_nao_abre`.
- Janela de carga: não se aplica (sem teste de velocidade nem E2E).
