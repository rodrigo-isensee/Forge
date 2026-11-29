---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-merge-commit
commit: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 (E14.394), FECHAR-MERGE-COMMIT no PR 1014

- ci: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438 verde

`gh pr checks` do head: todos os check-runs concluídos e verdes (suíte 1/5 a 5/5, bateria passos/python 3.14/verificações longas/pareceres, catraca, instalação, árvore já provada); os `skipping` são só os de push na develop.

Escopo: `bin/forge-fechar` (linha 224: `metodo=--squash` para `--merge`; o resto do diff são comentários), `tests/mutantes/v048-fechar-merge-commit.json`, 8 testes antigos que passam a esperar `--merge` e `MergeCommitNaDevelop` (2 testes) em `tests/test_forge_fechar.py`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FECHAR-MERGE-COMMIT: o merge real da develop sai `--merge --match-head-commit <head>` | `MergeCommitNaDevelop.test_merge_da_develop_e_merge_commit_preso_ao_head` | chamada única ao merge do gh, sem squash/rebase, presa ao head | passou; cai na base |
| `--dry-run` anuncia o mesmo método | `MergeCommitNaDevelop.test_dry_run_anuncia_merge_commit` | ausência de `--squash` e `--rebase` na saída | passou; cai na base |
| Fechamento existente não regride | 37 módulos `tests/test_*fechar*.py` | n/a | passou: `Ran 580 tests ... OK` |

## Vermelho antes do verde
`bin/forge-testes --vermelho 1d11afba2093470b14eaa09cd40413748db955cc --modulos test_forge_fechar`: os 2 testes novos `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=45; prova (asserção)=2` (os 45 são preexistentes), rc=0.

## Mutação
`bin/forge-mutante --cobertura --base 1d11afba...`: `não coberto: bin/forge-fechar` (shell, esperado; a única linha de guarda mudada é a 224, coberta por M1; a 1060, `mesclar_direto`, não mudou e M2 a cobre de bônus).
`bin/forge-mutante tests/mutantes/v048-fechar-merge-commit.json`:
```
forge-mutante: pedido=v048 rev=f8f451eb5b30 spec=6300a759a0088715f8b81fbf63e9adcceff6d53f6960377df3909b7bee7115b0
M1 · morreu · bin/forge-fechar:224
M2 · morreu · bin/forge-fechar:1060
```
rc=0, nenhum sobrevivente.

## Cenários e resultado real
Rodei em série (mutação, vermelho, 37 módulos), em cópia de revisão no head f8f451eb. O caminho da homolog (`--merge` com título e corpo) não mudou e segue coberto pelos módulos de promoção, que passaram.
