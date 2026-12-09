---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-carga-sem-razao-acumulada
commit: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1225, PR 1369, DEFEITO-MUTANTE-CARGA-ACUMULADA)

Diff lido: 9e5c478d..b6581bbf (`hooks/agentes.py`, `tests/test_agentes_medida_cgroup.py`, `tests/mutantes/v049-carga-sem-razao-acumulada.json`, `tests/mutantes/v049-o7-medida-container.json`, `tests/mutantes/v049-o7-medida-container-3.json`, `changelog.d/v049-carga-sem-razao-acumulada.md`) e o corpo do PR 1369.

## Conferências do brief
- Recusa por carga real: sem base, `nr_throttled` que sobe entre os dois instantes dá estrangulado (`test_sem_base_a_razao_de_estrangulamento_pesa`: `medir` 4.0 e `pesado.livre` falso). A trava de memória não está no diff (`limites_do_cgroup`, o mínimo com o MemAvailable e o piso iguais).
- `cpu.stat` ilegível segue `None`, nunca 0: no 1.º instante o `try` de sempre; no 2.º o `except` novo devolve `None` (`test_sem_base_cpu_stat_ilegivel_no_segundo_instante_nao_mede`, mutante CSR-M2 morreu).
- Espera de 1 s no prazo: a espera acontece uma vez por processo e só sem base válida (depois do 1.º `aperto_da_cpu`, `_THROTTLED` serve de base; `test_com_base_valida_nao_espera_o_segundo_instante`). Quem chama `medir`: hook `agentes` (prazo interno `PRAZO_DO_HOOK_S` 8 s, 10 s no `hooks.json`; `medir` e `pesado.livre` no mesmo processo, só a 1.ª espera), `pesado` PreToolUse (300 s), `vigia` no Stop por `calcular_teto` (10 s), `forge-mutante` (sem prazo de hook). Cabe.
- M5 e M8 de `v049-o7-medida-container.json` refeitos seguem o trecho novo (`}["nr_throttled"]` e `atual = nr_throttled()`) e provam o mesmo: rodados, morreram (M5 agora também pelo teste dos dois instantes). M3 e o M5 do `-3.json` saem com a razão apagada; a condição apagada está isenta com motivo.
- Tamanho: cerca de 25 linhas de código em `hooks/agentes.py`, um comportamento.
- Docs: nenhuma referência viva a `CPU_RAZAO`; as menções à razão ficam só em pareceres antigos (histórico) e no fragmento do changelog.
- PA-7 (`docs/engineering/achados-recorrentes.md`) conferido; nenhuma classe repetida neste diff.

## Verificação
- ci: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5 verde
- `gh pr checks 1369`: todos `pass` (run 48380855153 e 48380882337, `head_sha` b6581bbf pelo `gh api`), fora `bateria (espera parecer)` pendente, que espera este parecer.
- Testes do item: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_agentes_medida_cgroup` · 21 testes, OK.
- Mutantes (`bin/forge-mutante --processos 1`, ids CSR-M1, CSR-M2, CSR-M3, M5, M8): os cinco morreram; CSR-M1 morreu por erro (TypeError), ver A1.
- `bin/forge-mutante --cobertura --base 9e5c478d`: rc=0 (isenta da razão no lugar).
- `bin/forge-mutante --conferir --base 9e5c478d`: rc=1 só por ids repetidos entre specs (M2..M8 de `v049-o7-medida-container.json` também em `v049-ci-validate-pino.json` e `v049-apoio-cpu-periodo-zero.json`), já presentes na base; a `catraca (conferência)` do CI passou. Ver A2.

## Achados
- A1 (recomendado) tests/test_agentes_medida_cgroup.py:126 · CSR-M1 (`if False:`) morre por TypeError em `atual > None`, não pela asserção de comportamento; um mutante que devolva o ramo da razão acumulada (ou `antes = 0`) provaria o A2 do PR pela asserção 0.0.
- A2 (recomendado) tests/mutantes/v049-o7-medida-container.json:36 · ids M2..M8 repetidos com v049-ci-validate-pino.json e v049-apoio-cpu-periodo-zero.json fazem o `forge-mutante --conferir --base` sair 1; pré-existente na base, vira cartão para renomear os ids.

## Parecer
Aprovado. A correção faz o que o defeito pede e nada além: sem base válida, compara dois instantes do `cpu.stat` a 1 s, em vez da razão acumulada que prendia a máquina parada em estrangulada. A carga real segue recusando, a memória não muda, a leitura ilegível segue `None` nos dois instantes, a espera cabe nos prazos dos hooks e os mutantes refeitos provam o mesmo. Os dois achados são recomendados e viram cartão depois do merge.
