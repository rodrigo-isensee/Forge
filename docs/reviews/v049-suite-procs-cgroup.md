---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 4000ec6aa84690185f2229bcf9e7977b80bfef5b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.310, PR 1201, classe C)

Diff `ba53eebf..4000ec6a`: `scripts/suite-paralela.py`, `scripts/suite-partes.py`, `tests/test_suite_paralela.py`, `tests/mutantes/v049-suite-procs-cgroup.json`, `changelog.d/v049-suite-procs-cgroup.md`.

- ci: 4000ec6aa84690185f2229bcf9e7977b80bfef5b verde (`gh pr checks 1201`: suíte 1..10/10, instalação, catraca (conferência), árvore já provada, teto de pulados em pass; pendente só `bateria (espera parecer)`)
- teste novo: `tests.test_suite_paralela.Logica` 9 testes OK no head; antes do conserto o teste falha (a função não aceita o 6.º argumento)
- mutante: `bin/forge-mutante tests/mutantes/v049-suite-procs-cgroup.json` · `M1 · morreu · scripts/suite-paralela.py:284`; `--cobertura --base ba53eebf` · `coberta · scripts/suite-paralela.py:284 · M1`
- tamanho: 11 linhas de código, um comportamento, dentro do H1; nomes claros (`GB_POR_PROCESSO`, `folga_cgroup`)

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:284 · o ramo da folga do cgroup retorna antes de `carga_alta`: com folga de 12 a 16 GB em 4 núcleos e load alto, abre 3 processos onde a base abria 2 (S1); o conserto afrouxa o teto que já valia. Sugestão: `n = min(n, 2)` quando `carga_alta`, e um caso de teste disso.

## Sondas
- S1 · numero_de_processos({}, 4, 10.0, 15.0, 46.0, 15.0) no head e numero_de_processos({}, 4, 10.0, 15.0, 46.0) na base ba53eebf · espera: 2 nos dois (carga alta) · obtido: 3 no head ('folga do cgroup (15.0 GB livres...)'), 2 na base

## Parecer
Reprovado. O comportamento pedido está certo (folga pequena do cgroup cai para 1; sem cgroup e com `FORGE_SUITE_PROCS` nada muda, os três casos no teste), o mutante M1 morre e o CI do head está verde. Mas o novo ramo curto-circuita a regra de carga alta (R-TETO): `scripts/suite-paralela.py:284` · com cgroup limitado e folga em `[GB_POR_PROCESSO*(base-1), GB_POR_PROCESSO*base)`, a suíte abre `base-1` processos mesmo com load acima de `CARGA_MAX*nproc`, onde antes abria 2 · aplicar o mínimo das duas regras (folga e carga) e cobrir o caso folga 15 GB + load 10 em 4 núcleos · severidade: bloqueia. Na volta, uma guarda nova pede o seu mutante declarado.
