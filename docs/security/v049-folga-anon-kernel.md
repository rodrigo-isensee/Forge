---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 1406d4e041b0ef18b145f18485291d8068e35636
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1264, folga anon + kernel, volta 2, E1.652)

Revalidação por delta. A rodada anterior foi reprovada no 61bcad6e e está no git em 18a3f9df. Lido: `forge-check parecer delta` de 61bcad6e..1406d4e0 (`delta: nenhum arquivo do domínio mudou`). Fora do domínio mudou só tests/test_folga_anon_kernel.py. Li o teste porque nele estava o A2.

Gatilhos: controle do Forge (trava `R-TETO` do disparo de agentes e das pesadas), [afrouxa-regra: R-TETO], specs de mutante de guarda.

- ci: 1406d4e041b0ef18b145f18485291d8068e35636 verde (runs 47581161692 e 47581161757 no head, success; catraca e catraca (conferência) verdes; bateria (espera parecer) pendente, à espera deste parecer)

Resumo. O A2 fechou. O commit 1406d4e0 tira o `if ... skipTest` da sonda S5 (tests/test_folga_anon_kernel.py:124-125 no 61bcad6e). O arquivo ficou sem `skipTest`. A catraca do head está verde nas duas rodadas (S7), o que confirma que a contagem de pulos voltou a 41. O delta também troca `mkdtemp()` por `TemporaryDirectory` com `addCleanup` (tests/test_folga_anon_kernel.py:33-35). Isso só faz limpeza e não traz caminho novo. Defeito novo no delta: nenhum. bin/forge_apoio_testes.py é igual ao do 61bcad6e, e as sondas da rodada anterior, rodadas de novo no head, dão o mesmo resultado.

Testes afetados no head: `python3 -m unittest tests.test_folga_anon_kernel` deu `Ran 15 tests ... OK`. Os mutantes M1-M7 só têm prova no CI, e o CI está verde.

Achados anteriores: A1 (bloqueante) fechado em bf02b72e. A2 (bloqueante, tests/test_folga_anon_kernel.py:125, skipTest) fechado em 1406d4e0; a prova está em S7.

## Sondas
- S1 · na máquina real, 1 GiB escrito num memfd e limites_do_cgroup() da base ce25daf5 e do head lidos antes e durante · espera: as duas folgas caem cerca de 1 GB · obtido: base 3,943 para 2,816; head 10,434 para 9,454
- S2 · FORGE_CGROUP simulado: memory.max 12 GiB, anon 2 GiB, kernel 2 GiB, shmem 4 GiB, slab_reclaimable 0, memory.current 8 GiB · espera: folga de no máximo 4,0 GB · obtido: base 4,0, head 4,0
- S6 · simulado: kernel -20 GiB; shmem -4 GiB (inactive_file 2 GiB); slab_reclaimable 2 GiB com kernel 1 GiB · espera: conta antiga, igual à base · obtido: base 4,0/6,0/4,0 e head 4,0/6,0/4,0
- S7 · `gh pr checks 1264` e `gh run view 47581161757` (catraca do head 1406d4e0) · espera: catraca e conferência verdes, sem R-CONFORMIDADE de pulos · obtido: catraca pass, catraca (conferência) pass, run success no headSha 1406d4e0

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do delta, um teste afetado, sondas locais (memfd na própria máquina e cgroups simulados em pasta temporária) e leitura do CI. Não houve varredura externa nem mutante local. gitleaks, semgrep e zizmor não se aplicam, porque o delta não toca segredo nem workflow.
