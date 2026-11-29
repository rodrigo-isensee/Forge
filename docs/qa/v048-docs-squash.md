---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-docs-squash
commit: 4ef303c40e50677ba3f4d19a4725321542e2b410
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 DOCS-SQUASH-RESTANTES (E14.403), PR 1016, 1ª rodada

- ci: 4ef303c40e50677ba3f4d19a4725321542e2b410 verde

CI lido com `gh pr checks 1016` no head `4ef303c4`: bateria, bateria (python 3.14), suíte 1/5 a 5/5, catraca, catraca (conferência), instalação e teto de pulados em `pass`; o resto em `skipping`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Passo 6 de `docs/fechamento-integrador.md` diz merge commit e cita `R-FLUXO` | `test_passo_6_do_fechamento_usa_o_metodo_do_script` | o método dito é o do `bin/forge-fechar` | passou; cai na base |
| `docs/hooks.md` não chama o squash de método (só "recusa") | `test_hooks_md_diz_que_o_parecer_recusa_o_squash` | toda frase com o squash do merge contém "recusa" | passou; cai na base |
| O script mescla a `develop` por `--merge` | `test_o_script_mescla_a_develop_por_merge_commit` | n/a (âncora; passa também na base, esperado) | passou |
| Mapa de `bin/forge-testes` cobre o teste novo | `MapaCobreOQueOsTestesLeem` (tests/test_testes_tocados.py, 9 testes da classe de mapa) | `test_docs_metodo_merge` em `LEITORES_DE_TEXTO` e no `MAPA` do `bin/forge-fechar` | passou |

## Cenários e resultado real
Vermelho antes do verde, `bin/forge-testes --vermelho origin/develop --modulos test_docs_metodo_merge`:
```
vermelho: base=6cf0da5065a7 head=4ef303c40e50 módulos=test_docs_metodo_merge (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v048-docs-squash.md, docs/fechamento-integrador.md, docs/hooks.md
mantidos no HEAD: tests/test_docs_metodo_merge.py
...test_hooks_md_diz_que_o_parecer_recusa_o_squash · H=ok · B=falha · prova (asserção)
...test_o_script_mescla_a_develop_por_merge_commit · H=ok · B=ok · não prova (passa na base)
...test_passo_6_do_fechamento_usa_o_metodo_do_script · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=2
```
`python3 -m unittest tests.test_docs_metodo_merge`: 3 testes, OK. `python3 -m unittest tests.test_testes_tocados -k MapaCobre`: 9 testes, OK, 364 s.

Leitura do diff: as menções restantes a squash nos dois docs são históricas e corretas (passo 3, "squash vazio de um PR duplicado"; linha 105, "merge por squash ou merge commit" como condição de tolerância), fora do escopo da etapa.
