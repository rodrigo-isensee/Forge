---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-copia-da-branch
commit: 9dea3c61a08b455761e67951295d3d724d189068
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.399, PR 1212): o --dry-run do forge-fechar para na cópia da branch como a rodada real

Aprovado no head 9dea3c61. Sem achado.

- ci: 9dea3c61a08b455761e67951295d3d724d189068 verde
Check-runs do sha 9dea3c61 lidos pela API de commits do GitHub: todos `success`, fora cinco (`push na develop`, `cobertura` e `árvore já provada`) `skipped` por desenho.

## Critério → teste → resultado
Obrigação: FECHAR-DRYRUN-COPIA-CERTA (o ensaio não passa onde a rodada real para) e FECHAR-COPIA-CERTA (a rodada real segue igual).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--dry-run` na cópia principal, na própria branch, para com rc 1, mesma mensagem da rodada real, nada chamado | DryRunNaCopiaDaBranch.test_dry_run_na_copia_da_branch_para_como_a_rodada_real | cópia principal = árvore da branch | passou; cai na base (vermelho) |
| com `--sem-limpar` segue | test_dry_run_na_copia_da_branch_com_sem_limpar_segue | `sem_limpar=1` | passou |
| de outra cópia segue | test_dry_run_de_outra_copia_segue | `$1` vazio (branch sem worktree) | passou |
| branch numa worktree ligada segue | test_dry_run_com_a_branch_em_worktree_ligada_segue | árvore distinta da principal | passou |
| rodada real não mudou de comportamento (função extraída) | CopiaCerta em tests/test_fechar_ci_topo.py (inalterado) | cópia principal na branch | passou |

## Cenários e resultado real
Diff conferido contra o brief: `bin/forge-fechar` (a conferência virou a função `parar_na_copia_da_branch`, chamada no começo do `--dry-run` e no ponto antigo da rodada real), o teste novo, a spec nova `v049-fechar-dryrun-copia-da-branch.json` (M1 a M6) e o M4 de `v0481-fechar-ci-topo.json` realinhado ao `$1`. Sem escopo fora dos CA.

Vermelho antes do verde (`LC_ALL=C.UTF-8 bin/forge-testes --vermelho b75f9f54 --modulos test_forge_fechar`, rc 0):

```
vermelho: base=b75f9f5404ae head=9dea3c61a08b módulos=test_forge_fechar (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-dryrun-copia-da-branch.md
tests.test_forge_fechar.DryRunNaCopiaDaBranch.test_dry_run_na_copia_da_branch_para_como_a_rodada_real · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=72; prova (asserção)=1
```

Os outros três testes novos passam na base de propósito: guardam que a parada não vaza para `--sem-limpar`, para outra cópia nem para worktree ligada (parar demais seria regressão).

Testes afetados, `LC_ALL=C.UTF-8 bin/forge-testes tests/test_fechar_ci_topo.py tests/test_fechar_faixas.py tests/test_forge_fechar.py`: 87 testes, OK (63,7 s). A falha de `test_fechar_faixas` com `LANG=en_US.UTF-8` é antiga (FECHAR-FAIXAS-BASH53) e não é deste PR.

Mutantes: não rodados nesta máquina; ficam para o CI diário. Conferência da lista contra o diff, à mão (o `--cobertura` marca shell só como `não coberto: bin/forge-fechar`, por arquivo): as guardas mudadas têm mutante, a de `-n/-d` em M1, a de igualdade com a árvore comum em M2, a de `sem_limpar` em M3, a parada em M4, e as duas chamadas em M5 (dry-run) e M6 (rodada real). `forge-mutante --conferir --base b75f9f54`: "o trecho de cada spec do diff está no lugar".
