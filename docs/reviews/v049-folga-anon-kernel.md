---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-folga-anon-kernel
commit: 1406d4e041b0ef18b145f18485291d8068e35636
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.650, PR 1264, revalidação da volta 2: folga do cgroup = memory.max menos anon, shmem e kernel sem o slab recuperável)

- ci: 1406d4e041b0ef18b145f18485291d8068e35636 verde
- delta lido: `forge-check parecer delta` deu o intervalo `61bcad6e..1406d4e0` e só `tests/test_folga_anon_kernel.py` no domínio. O resto foi lido nas rodadas anteriores (4fe125aa e 61bcad6e). O critério é o mesmo, sem `critério mudou:`.

## Parecer
Aprovado no head 1406d4e0, só no delta da volta 2. CI do head lido em `gh pr checks 1264` (run 47581161692, headSha 1406d4e0): suíte 10/10, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), instalação, teto de pulados, árvore já provada, `catraca` e `catraca (conferência)` verdes; pendente só `bateria (espera parecer)`, que espera os pareceres. Rótulo `afrouxa-regra` (R-TETO) no PR.

**A2 da rodada anterior fechou.** `tests/test_folga_anon_kernel.py:33-35`: o `mkdtemp()` virou `TemporaryDirectory()` com `addCleanup(pasta.cleanup)`; rodar o módulo deixa o `$TMPDIR` com o mesmo número de entradas (771 antes e depois).

**A3 da rodada anterior fechou.** O `skipTest` da sonda S5 saiu (`tests/test_folga_anon_kernel.py:121-135`); os pulados voltam ao teto e a `catraca` do head está verde. A sonda passa a exigir `/proc/meminfo`, que o próprio `hooks/agentes.py:176,195` lê; a suíte roda em Linux (CI e contêiner), sem defeito.

**Defeito novo no delta: nenhum.** O delta só toca o teste: nenhuma guarda de código mudou, e os mutantes M1 a M7 seguem os mesmos; o `addCleanup` da pasta e os da S5 são independentes, sem efeito da ordem.

**Testes afetados (FORGE_SUITE_PROCS=1).** `tests.test_folga_anon_kernel`: 15 OK. Suíte completa: CI verde.

**Regras.** R-TETO afrouxada só na medida, com o rótulo do dono; R-NEUTRO e R-CUSTO sem mudança no delta; segurança pelo parecer do `security-engineer`, sem refazer.
