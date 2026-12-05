---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 4fe125aa852b90cb4cacc40db60bc35e6464b927
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.599, PR 1264, folga do cgroup = memory.max menos anon e kernel)

- ci: 4fe125aa852b90cb4cacc40db60bc35e6464b927 verde

## Achados
- A1 (recomendado) bin/forge_apoio_testes.py:28 · shmem/tmpfs entra em `file`, não em `anon`, e sem swap não se libera: a conta nova o vê como livre (a antiga o via ocupado). Sem gatilho aqui (shmem 0, swap.max 0, TMPDIR em overlay); somar `stat.get("shmem", "0")` ao usado fecha. Vira cartão.
- A2 (recomendado) tests/test_folga_anon_kernel.py:30 · `tempfile.mkdtemp()` no setUp sem `addCleanup(shutil.rmtree, ...)`: cada teste deixa uma pasta em $TMPDIR. Trocar por `TemporaryDirectory` com `addCleanup`.

## Sondas

## Parecer
Aprovado no head 4fe125aa (classe C pelo `forge-check pr`: sensível da catraca `bin/forge-testes`; review, QA e segurança). CI do head lido em `gh pr checks 1264`: tudo verde fora `bateria (espera parecer)`, que espera este parecer.

**Desenho contra o cartão (E1.592, ordem do Controlador de 16h05).** Um comportamento só: em `limites_do_cgroup`, ocupado = `anon + kernel` de `memory.stat`; folga = `memory.max − ocupado`, no mínimo 0. Código: 6 linhas em `bin/forge_apoio_testes.py` e 1 no MAPA de `bin/forge-testes`, dentro do teto H1. Commits em Conventional Commits, fragmento `changelog.d/v049-folga-anon-kernel.md` presente, corpo do PR com a tabela de ataques e o `[afrouxa-regra: R-TETO]` no título.

**A conta nova ainda barra perto do teto.** Processos (`anon`) e kernel (slab, pilhas, page tables, inclusive o slab recuperável, o que é conservador) somam direto; o `memory.current` baixo não dá folga. `test_anon_mais_kernel_perto_do_teto_barra_mesmo_com_current_baixo` (0,5 GB com current de 1 GB) e `test_anon_mais_kernel_acima_do_teto_da_zero` provam. Medida real deste container: max 12,0 GB, anon 2,63, kernel 4,05 → folga 5,3 GB, contra 1,7 GB da conta antiga (current 12,49 − inactive 1,86).

**A conta antiga vale sem os campos.** `KeyError` (campo faltando, kernel anterior ao campo `kernel`) e `ValueError` (valor ilegível) caem em `memory.current − inactive_file`; sem `memory.stat`, sem desconto; sem `memory.current`, o `IndexError` já existente zera a medida (None, None) e o chamador cai no nó. Os 5 testes de borda cobrem cada ramo.

**shmem/tmpfs (risco do autor): não bloqueia.** O risco é real em teoria: páginas de tmpfs e `/dev/shm` são contadas em `file` (e `shmem`), não em `anon`, e sem swap (`memory.swap.max` = 0 aqui) não são liberáveis, então a conta nova as trata como folga. Mas não há gatilho provado: neste container `shmem 0`, o `$TMPDIR` é overlay em disco, `/dev` tmpfs com 0 usados, e nada em `bin/`, `scripts/` ou `tests/` escreve em `/dev/shm`. Fica como A1 (recomendado), com conserto de uma soma, para cartão depois do merge.

**Teste que cai sem o conserto.** Com o `bin/forge_apoio_testes.py` da base (`ce25daf5`) no lugar, `tests.test_folga_anon_kernel` dá `FAILED (failures=3)` (cache ativo grande, perto do teto, acima do teto); no head, OK.

**Mutantes (guardas mudadas).** Spec `tests/mutantes/v049-folga-anon-kernel.json`: M1 tira `KeyError` (exceção sobe, `test_sem_kernel_vale_a_conta_antiga` erra), M2 tira `ValueError` (`test_campo_ilegivel_vale_a_conta_antiga`), M3 zera o kernel (o teste de perto do teto dá 5,5 no lugar de 0,5). Cada `de` aparece uma vez na fonte (`grep -cF` = 1). M1 e M2 da `v048-piso-pelo-cgroup.json` realinhados à linha nova, com os mesmos testes, que seguem pela conta antiga (fixtures sem `kernel`). A mutação roda no CI (não rodei mutante local).

**Testes afetados (FORGE_SUITE_PROCS=1).** `tests.test_folga_anon_kernel tests.test_piso_cgroup`: 17 OK; `tests.test_testes_tocados.PlanoAfetados.test_arquivos_de_controle_levam_todo_modulo_que_os_exercita`: OK. Suíte completa: CI verde.

**Regras.** R-TETO afrouxada só na medida (teto e piso não mudam), com o rótulo pedido ao dono (DECISÃO DO DONO 2026-12-05 13:34 P2 (a)); R-NEUTRO sem nada de projeto; R-CUSTO sem custo novo; segurança pelo parecer do `security-engineer`, sem refazer.
