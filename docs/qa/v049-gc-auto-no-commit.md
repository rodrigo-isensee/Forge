---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-gc-auto-no-commit
commit: 8f70fd8616e334be1dab0b206946f326fc8b5d37
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-gc-auto-no-commit (E1.630, PR 1265)

- ci: 8f70fd8616e334be1dab0b206946f326fc8b5d37 verde

Escopo: diff de `bin/forge-copia` (`SEM_GC` no `git clone`), `bin/forge-testes` (linha do MAPA), `tests/test_forge_copia_gc.py`, spec `tests/mutantes/v049-gc-auto-no-commit.json` e `de` das specs `v048-forge-copia-origem-2` (M16) e `v0481-copia-base` (M6). Sem suíte completa nem mutação local (mutantes no CI, como o brief manda).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| COPIA-GC-AUTO: clone nasce com `gc.auto 0` e `maintenance.auto false` no config local | `GcAuto.test_clone_nasce_com_gc_auto_0_e_sem_manutencao_automatica` | config global ligando a limpeza; vale o local | passou (cai na base) |
| commit no clone não dispara `gc --auto` nem `maintenance run --auto`; saída abaixo de 4 KB | `GcAuto.test_commit_no_clone_nao_roda_a_limpeza_e_a_saida_fica_abaixo_de_4_kb` | limite de 4096 bytes; trace sem `maintenance`/`gc` | passou (cai na base) |
| worktree não grava gc no config do repositório principal | `GcAuto.test_worktree_nao_grava_gc_no_config_do_repositorio_principal` | repositório principal intocado | passou (guarda de regressão; passa também na base, como esperado) |

## Vermelho antes do verde
Equivalente manual do `forge-testes --vermelho` (a trava R-TETO ficou com a vez de outra sessão por mais de 13 min e o `forge-testes` não saiu da fila): o `bin/forge-copia` de `origin/develop` numa cópia em `$TMPDIR` com os testes do head, `python3 -m unittest tests.test_forge_copia_gc`: `Ran 3 tests ... FAILED (failures=2)`; caem o teste do config (gc.auto) e o do commit (`trace: run_command: git maintenance run --auto --no-quiet --no-detach`). No head: `Ran 3 tests ... OK`. Não é o comando oficial: a saída `vermelho: base=… head=…` não está colada.

## Mutantes e specs alinhadas
- Guarda nova: uma, a linha do `git clone` com `*SEM_GC`. O mutante M1 (`de` = linha nova, `para` = linha da base) declara os dois testes do módulo; ambos caem na base como acima, então M1 morre. O `de` casa uma vez em `bin/forge-copia` (conferido por contagem). A rodada oficial do `forge-mutante` fica no CI; não rodei.
- `SEM_GC` é constante, não condição: nenhuma outra guarda mudou.
- Specs alinhadas: só duas trazem a linha do clone (M16 de `v048-forge-copia-origem-2`, M6 de `v0481-copia-base`); as duas agora têm `*SEM_GC` e o `de` casa com o arquivo, com a mesma condição (`para` segue `if False:`). A isenção em `v048-forge-copia-origem-3` cita texto antigo, histórico e sem efeito.
- `bin/forge-testes`: a linha do MAPA de `bin/forge-copia` inclui `test_forge_copia_gc`.

## CI do head
`gh pr checks 1265`: todos os checks do head verdes (suíte 1 a 10, instalação, passos, pareceres, verificações longas, teto de pulados, catraca e conferência); só pende `bateria (espera parecer)`, que espera este parecer.
