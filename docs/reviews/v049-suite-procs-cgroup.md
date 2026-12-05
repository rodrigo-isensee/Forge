---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-suite-procs-cgroup
commit: 819a8d2dd5a588fae9baaf03c294e9ff358b7413
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.310 e E1.320, PR 1201, classe C), rodada 2

Rodada 1 (E1.310, `4000ec6a`): diff `ba53eebf..4000ec6a` em `scripts/suite-paralela.py`, `scripts/suite-partes.py`, `tests/test_suite_paralela.py`, `tests/mutantes/v049-suite-procs-cgroup.json`, `changelog.d/v049-suite-procs-cgroup.md`; reprovado pelo A1.

## Delta lido
`forge-check parecer delta docs/reviews/v049-suite-procs-cgroup.md` (`revalida: sim`). Diff `4000ec6a..819a8d2d`, voltas 1 e 2 da E1.305: `scripts/suite-paralela.py` (+5 -2), `tests/test_suite_paralela.py` (+8), `tests/mutantes/v049-suite-procs-cgroup.json` (M2 a M5 e a isenta da :282 da base).

- ci: 819a8d2dd5a588fae9baaf03c294e9ff358b7413 verde
- checks lidos: `gh pr checks 1201`, run 47467679828 no head: suíte 1..10/10, instalação, catraca (conferência), árvore já provada, teto de pulados em pass; pendente só `bateria (espera parecer)`
- A1: `scripts/suite-paralela.py:285` calcula `teto = min(2, base) if alta else base`; o ramo da folga só retorna com `n <= teto` e, acima, cai em `if alta` com `min(2, base)`. Sem carga alta, `n < base = teto`; logo o resultado é `min(folga // GB_POR_PROCESSO, teto)`, o mínimo das duas regras. A S1 da rodada 1 agora dá 2, igual à base.
- teste novo: `tests.test_suite_paralela.Logica` 10 testes OK no head; `test_cgroup_com_carga_alta_nao_passa_de_dois` cobre a S1 do review, a S1 da segurança, o A1 do QA (load 20 de 16 núcleos), folga abaixo do teto (1) e sem carga alta (3)
- mutantes, um por vez (`bin/forge-mutante --processos 1 --ids <id> tests/mutantes/v049-suite-procs-cgroup.json`): `M2 · morreu · scripts/suite-paralela.py:288`, `M3 · morreu · :285`, `M4 · morreu · :290`, `M5 · morreu · :284`
- cobertura (`--cobertura --base ba53eebf`): `coberta` em :285 (M3), :286 (M1), :288 (M2), :290 (M4); `isenta · scripts/suite-paralela.py:282(base)`: procede, a condição da base virou a atribuição `alta = ...` da :284, que o M5 muta e mata
- tamanho: 16 linhas de código no item, um comportamento, dentro do H1

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:284 · resolvido na rodada 2: o ramo da folga do cgroup respeita `teto = min(2, base)` com carga alta (:285, :288). Rodada 1: folga 15 GB, load 10 em 4 núcleos abria 3 processos onde a base abria 2 (S1).

## Sondas
- S1 · numero_de_processos({}, 4, 10.0, 15.0, 46.0, 15.0) no head e numero_de_processos({}, 4, 10.0, 15.0, 46.0) na base ba53eebf · espera: 2 nos dois (carga alta) · obtido: rodada 1, 3 no head e 2 na base; rodada 2, 2 no head (caso no teste novo)

## Parecer
Aprovado. O comportamento pedido segue certo (folga pequena do cgroup cai para 1; sem cgroup e com `FORGE_SUITE_PROCS` nada muda), o A1 fechou com a menor mudança que aplica o mínimo das duas regras (folga e carga, R-TETO), o teste do cruzamento prova os dois sentidos, cada guarda mudada tem mutante que morre e o CI do head está verde.
