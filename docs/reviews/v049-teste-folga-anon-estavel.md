---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-folga-anon-estavel
commit: bd9e11afdf7d2c772feb49209fb126d05fb39b5d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1427, PR 1389, teste da folga de memória com /proc forjado)

- ci: bd9e11afdf7d2c772feb49209fb126d05fb39b5d verde

## Escopo lido
Diff `add31a5d..bd9e11af`: `tests/test_folga_anon_kernel.py` (sonda S5, +9/-8) e o fragmento `changelog.d/v049-teste-folga-anon-estavel.md`. Produção intocada; lidos `hooks/agentes.py:102-113` e `:175-188` e `bin/forge_apoio_testes.py:13` para conferir o caminho que o teste exercita.

## CI
`gh pr checks 1389` no head bd9e11af: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados e árvore já provada, todos `pass` (run 48602054450). A `catraca` e a `catraca (conferência)` rodaram de novo depois da edição da descrição do PR (run 48603189547, `pull_request`, 17:22:18Z, mesmo SHA) e passaram. Pendente só `bateria (espera parecer)`, que espera este parecer.

## Leitura
1. Faz o pedido (E1.1419): a sonda deixa de ler o MemAvailable real, cuja oscilação entre as duas leituras derrubava o CI de PRs alheios, e passa a ler um `meminfo` forjado via `FORGE_PROC`, que a produção já aceita (`hooks/agentes.py:180`).
2. A prova fica e fica mais forte: o teste confirma antes que a folga do cgroup forjado é 64 GiB (`apoio.limites_do_cgroup()`, o mesmo módulo que `agentes.limites_do_cgroup` carrega em `hooks/agentes.py:108-111`) e exige `medir()[1] == 3.0`, igualdade exata (3·1024² kB / GB_KB) em vez de `<=` contra um valor móvel. Com `FORGE_PROC` simulado e `FORGE_CGROUP` presente, `limites_do_cgroup(simulado)` segue lendo o cgroup forjado, então o ramo do `min` (`:187-188`) é o mesmo que o teste antigo cobria.
3. Prova de que o teste cai: a descrição do PR registra o mutante `min` → `max` em `hooks/agentes.py:188` com `AssertionError: 64.0 != 3.0`; não rerrodei (brief: sem mutação). Sem guarda nova nem mudada no diff, sem spec de mutantes exigida.
4. Isolamento: `mock.patch.dict` restaura o ambiente; o `/proc` forjado vive na pasta temporária do `setUp`; `sys.path` limpo por `addCleanup`. Sem dependência de hora nem da máquina.
5. Rodei só o módulo do diff: `python3 -m unittest tests.test_folga_anon_kernel` → `Ran 15 tests ... OK`.
6. Commit único `test(folga): ...` em Conventional Commits, com o fragmento do changelog; tamanho bem abaixo do teto H1 (só teste).

## Parecer
Aprovado. O diff troca uma comparação instável com a máquina por um valor fixo do `/proc` forjado, mantendo (e apertando) a prova de que `medir()` não passa do MemAvailable. Sem achados.
