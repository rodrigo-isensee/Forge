---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: ecd325480e2736396b7d9ea7ef80f44600351d17
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-limpeza-jarvis-forge (E1.1011, PR 1329, volta 1, delta 119ed2be..ecd32548)

- ci: ecd325480e2736396b7d9ea7ef80f44600351d17 verde

`gh pr checks 1329` no head: tudo `pass`, fora `bateria (espera parecer)` (pendente, espera este parecer). A1, A2 e A3 do parecer anterior resolvidos.

## Delta reconferido
- Specs renomeadas para `v049-limpeza-jarvis-forge.json` e `-2.json` (mesmo `pedido` base, ids M1 a M15 únicos); a troca de nome não está no brief declarado e confere no delta (A1 resolvido). M3 acompanha o `python3 -I`.
- `scripts/jarvis-forge`: reentrada no tmux repassa `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO`; a ferramenta roda em `timeout ... python3 -I`.
- Testes: tmux falso com `env -i`, ferramenta falsa em Python que grava `sys.flags.isolated`; novos `test_dentro_do_tmux_o_opt_out_e_o_teto_chegam_a_sessao` e `test_a_ferramenta_roda_isolada_mesmo_com_pythonpath`.

## Testes afetados
`FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_jarvis_forge_limpeza`: `Ran 13 tests ... OK`.

## Mutantes
`bin/forge-mutante tests/mutantes/v049-limpeza-jarvis-forge.json tests/mutantes/v049-limpeza-jarvis-forge-2.json` (uma rodada, semáforo com folga na 2.ª tentativa): M1 a M15 todos `morreu`, nenhum sobrevivente.
`bin/forge-mutante --cobertura --base 119ed2be`: toda linha `coberta` (inclui :21 e :27, A3 resolvido, e :127, :353).
