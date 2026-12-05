---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 61bcad6e4366270c0097720343a6f96545453d98
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.626, PR 1264, revalidação da volta 1: folga do cgroup = memory.max menos anon, shmem e kernel sem o slab recuperável)

- ci: 61bcad6e4366270c0097720343a6f96545453d98 verde
- delta lido: `forge-check parecer delta` deu o intervalo `4fe125aa..61bcad6e` e estes arquivos no domínio: `bin/forge_apoio_testes.py`, `changelog.d/v049-folga-anon-kernel.md`, `tests/mutantes/v049-folga-anon-kernel.json` e `tests/test_folga_anon_kernel.py`. O resto foi lido na 1.ª rodada (4fe125aa). O critério é o mesmo, sem `critério mudou:`.

## Achados
- A2 (recomendado) tests/test_folga_anon_kernel.py:33 · segue aberto da 1.ª rodada: `mkdtemp()` no setUp sem `addCleanup(shutil.rmtree, ...)`; 15 pastas sobram em $TMPDIR por rodada. Trocar por `TemporaryDirectory` com `addCleanup`. Vira cartão.
- A3 (recomendado) tests/test_folga_anon_kernel.py:125 · o `skipTest` novo sobe os pulados de 41 para 42, único motivo da catraca vermelha (run 47571173802, R-CONFORMIDADE); o corpo do PR declara só R-TETO. Declarar o R-CONFORMIDADE para o rótulo do dono, ou tirar o skip.

## Parecer
Aprovado no head 61bcad6e, só no delta da volta 1. CI do head lido em `gh pr checks 1264`: suíte 10/10, bateria (passos, pareceres, verificações longas, python 3.14), instalação, teto de pulados e árvore já provada verdes; vermelhos só `catraca` e `catraca (conferência)`, e pendente `bateria (espera parecer)`, que espera os pareceres.

**A1 fechou.** `bin/forge_apoio_testes.py:29-32`: ocupado = `anon + shmem + kernel - slab_reclaimable`. O shmem (tmpfs, memfd), que sem swap não se libera, passa a ocupar; o slab recuperável, que o kernel libera, sai, o que tira o conservadorismo da 1.ª rodada. `test_shmem_ocupa_e_slab_recuperavel_grande_nao` prova a conta (12 − (2 + 3 + 1)), e `test_sonda_s2_shmem_nao_vira_folga` prova que 4 GiB de shmem não viram folga nas duas contas.

**Defeito novo no delta: nenhum.** A guarda nova (`if min(anon, shmem, slab) < 0 or slab > kernel: raise ValueError`) cobre o campo forjado sem buraco: o kernel negativo cai pelo `slab > kernel`, já que o slab é não negativo ali; o `ValueError` cai no `except` já existente e vale a conta antiga, que nunca dá mais folga sem dado. `KeyError` de qualquer um dos quatro campos (kernel anterior ao campo `kernel`, cgroup sem `slab_reclaimable`) cai na mesma conta antiga (`test_sem_shmem_ou_sem_slab_recuperavel_vale_a_conta_antiga`). O resultado continua com `max(0.0, …)`. As fixtures antigas ganharam `ZERO` (shmem e slab 0) e seguem pela conta nova com os mesmos valores esperados. O fragmento `changelog.d` descreve a conta nova e as três saídas para a conta antiga. Código: 12 linhas no delta, dentro do teto H1, um comportamento só.

**Mutantes (guardas mudadas).** Spec `tests/mutantes/v049-folga-anon-kernel.json`, M1 a M7, um por troca: M1 e M2 nas duas exceções, M3 a M5 em cada termo da soma (kernel, shmem, slab), M6 e M7 em cada ramo da guarda nova (negativo, slab acima do kernel), cada um com o teste do ramo de falha, sem ler o texto da fonte. Cada `de` aparece na fonte. A mutação roda no CI, sem mutante local, como pede o brief.

**Testes afetados (FORGE_SUITE_PROCS=1, um por vez).** `tests.test_folga_anon_kernel`: 15 OK; `tests.test_piso_cgroup`: 9 OK. Suíte completa: CI verde.

**Regras.** R-TETO afrouxada só na medida, com o rótulo pedido ao dono (DECISÃO DO DONO 2026-12-05 13:34 P2 (a)); a catraca do head pede o mesmo rótulo pelos pulados (A3), sem defeito de código; R-NEUTRO sem nada de projeto; R-CUSTO sem custo novo; segurança pelo parecer do `security-engineer`, sem refazer.
