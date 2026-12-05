---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teto-sem-vez
commit: 2b4b6117d1b6682d047b6195375067943c241d4a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.368, PR 1208, teto do forge-mutante sem a vez do semáforo)

Diff `a21f9235..2b4b6117` lido: `bin/forge-mutante` (`esperar_a_vez` devolve a causa; `teto_sem_vez` novo; `main` recusa com saída 2), mapa de `bin/forge-testes`, `tests/test_forge_mutante_teto.py` (novo), ajuste em `test_forge_mutante.py` e `test_testes_tocados.py`, SR-M2 realinhado, spec M1 a M7. O commit depois dele (`fdad88e6`) é só o parecer do review. Todas as rodadas locais com `FORGE_SUITE_PROCS=1` e `/proc` simulado (`FORGE_PROC`, `FORGE_NPROC=4`, carga 0, 32 GB livres): nada de carga real.

- ci: 2b4b6117d1b6682d047b6195375067943c241d4a verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem a vez (rc 3) e carga alta: recusa, rc 2, "tente de novo", rodada não começa | `TetoSemAVez.test_rc3_e_carga_alta_recusa` | load1/nproc acima do teto | passou |
| Sem a vez e pouca memória: recusa | `test_rc3_e_pouca_memoria_recusa` | memória abaixo do mínimo | passou |
| Prazo vencido ou erro ao chamar o `--rodada` vale como sem vez | `test_semaforo_com_erro_mede_e_recusa` | erro do `--rodada` | passou |
| Com folga, segue com aviso | `test_rc3_com_folga_segue_com_aviso` | abaixo do teto | passou |
| Sem medida (loadavg ou meminfo ausente), segue com aviso | `test_sem_medida_segue_com_aviso` | medida ausente | passou |
| Mapa do `forge-testes` roda o teste novo | `test_testes_tocados` (2 testes) | mapa | passou |
| Entrada validada com a vez recusada segue verde sob folga | `MedidaDaVagaPesada.test_a_linha_modo_mutante_...` | /proc simulado | passou |
| SR-M2 (o forge-mutante pede a vez) continua provado | `test_semaforo_rodada` | linha realinhada | passou |

## Cenários e resultado real
Vermelho antes do verde, `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho a21f9235 --modulos test_forge_mutante_teto`:
```
vermelho: base=a21f9235ec6f head=2b4b6117d1b6 módulos=test_forge_mutante_teto (restrito por --modulos)
revertidos à base: bin/forge-mutante, bin/forge-testes, changelog.d/v049-mutante-teto-sem-vez.md
(cinco testes) · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=5
```
Mutantes, um por vez (`bin/forge-mutante tests/mutantes/v049-mutante-teto-sem-vez.json --ids Mn`), todos `morreu`: M1 (:1286), M2 (:1285), M3 (:1304), M4 (:1308), M5 (:1308), M6 (:1308), M7 (:1394). SR-M2 (`v048-semaforo-agentes.json --ids SR-M2`): `morreu · bin/forge-mutante:1393`. A cobertura `--cobertura --base a21f9235` lista as quatro condições mudadas (1286, 1304, 1308, 1394) como cobertas; nenhuma sem mutante.

Afetados juntos: 26 testes (`test_semaforo_rodada`, `MedidaDaVagaPesada`, `test_forge_mutante_teto`, `MapaCobreOQueOsTestesLeem`, o renomeado do `test_testes_tocados`): OK.

Observação do ambiente: sem o `/proc` simulado, a máquina real estava acima do teto (load1/nproc 1,00 contra 0,75) e a rodada recusou com saída 2 e a causa, o comportamento pedido.
