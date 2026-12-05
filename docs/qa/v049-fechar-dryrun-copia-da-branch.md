---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-copia-da-branch
commit: edbb5701dbd1f27810a24010aa8e45b985c8a725
parecer: aprovado
escopo: incremental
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

## Rodada 2 (E1.410): revalidação do delta 27a63e56..edbb5701

Aprovado no head edbb5701. Sem achado.

- ci: edbb5701dbd1f27810a24010aa8e45b985c8a725 verde
Check-runs do sha edbb5701 lidos pela API de commits do GitHub: todos `success`, fora cinco (`push na develop`, `cobertura` e `árvore já provada`) `skipped` por desenho.

Delta (`git diff 27a63e56 edbb5701`): só `tests/test_forge_fechar.py` (5 inserções, 4 remoções); `bin/forge-fechar` sem mudança. Duas mudanças: (1) `assertNotIn("null directory", r.stderr)` em `test_dry_run_de_outra_copia_segue`; (2) a classe `DryRunNaCopiaDaBranch` e o `if __name__ == "__main__"` trocaram de ordem, a classe agora antes do `unittest.main()`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FECHAR-DRYRUN-COPIA-CERTA: sem a árvore de `$ref` a guarda sai antes do `cd ""` (M1) | test_dry_run_de_outra_copia_segue | `$1` vazio | passou; a asserção nova pega o `cd: null directory` do bash 5.3 que o M1 produz |
| os 4 testes da classe rodam também por `python3 tests/test_forge_fechar.py` | DryRunNaCopiaDaBranch (4) | classe antes do `unittest.main()` | passou |

- Falso verde: "null directory" é o texto do `cd ""` neste bash (o `cd ""` imprime `cd: null directory`, rc 1, bash 5.3.9). O M1 troca o `return 0` por `:`, o código segue até o `cd "$1"` com `$1` vazio e essa linha sai em stderr, que a asserção vê. O teste já caía no M1 pelo rc; a asserção cobre o caso de o `cd` falhar sem mudar o rc.
- Falso vermelho: no caminho real (sem mutação) o stderr não traz a frase; passou em todas as execuções abaixo. Nada legítimo do `--dry-run` escreve "null directory".
- Mutante: não rodado nesta máquina (ordem do brief); o M1 foi provado morto pelo autor (E1.404). Sem mudança em `bin/` nem linha de guarda nova, a conferência de lista da rodada 1 segue valendo.

Execução (`LC_ALL=C.UTF-8`, cópia de revisão, sem `-I`):

```
python3 -m unittest tests.test_forge_fechar.DryRunNaCopiaDaBranch -v   -> Ran 4 tests, OK
python3 tests/test_forge_fechar.py DryRunNaCopiaDaBranch -v            -> Ran 4 tests, OK
python3 -m unittest tests.test_forge_fechar                            -> Ran 73 tests, OK (46,5 s)
python3 tests/test_forge_fechar.py                                     -> Ran 73 tests, OK (45,2 s)
```

Vermelho antes do verde: não há teste novo; a asserção reforça um teste que já cai no M1, e o vermelho do teste da rodada 1 (rc 0) segue valendo.
