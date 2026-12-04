---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-o7-medida-container
commit: 5a4bdb8b261f717d4a28f25ccef991965aeef9b3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 o7-medida-container (PR 1195, E1.284)

Ordem do dono 04/12: só os módulos afetados, um por vez; suíte inteira e mutação grande ficam no CI. 
## Achados
- A2 (recomendado) tests/mutantes/v049-o7-medida-container-2.json:1 · as três specs repetem os ids M1 a M8; a rodada conjunta recusa ("id de mutante repetido entre as specs", rc=2). Cada spec passa sozinha; renumerar (M9 em diante) depois do merge. Cartão.

## Revalidação do delta (68ba8c41..5a4bdb8b)
- `forge-check parecer delta`: hooks/agentes.py (aperto da CPU com leitura gravada em CPU_ARQUIVO, razão sem base, aviso sem cpu.stat, FORGE_CGROUP só aperta e vira escape), tests/test_agentes_medida_cgroup.py e as três specs de mutantes.
- A1 do parecer anterior (fronteira 3,0 GB e piso exato sem teste): coberto por `test_fronteira_exata_3_gb_e_piso_exato_admitem` e pelo mutante M2 da spec 3 (hooks/pesado.py:189) morrendo.
- `python3 -m unittest tests.test_agentes_medida_cgroup`: 18 OK.
- `bin/forge-testes --vermelho 7a1469ee4860390d62eb76759f8387a9e68e558d --modulos test_agentes_medida_cgroup` (head=7b6657df79a8, acima do código só pareceres): rc=0, prova (API ausente)=18; nenhum teste cai no HEAD.
- `bin/forge-mutante --base 68ba8c417f14035191dbc13be9c8652e2667eec7`, uma spec por vez (rev=7b6657df): spec 1 M1 a M8 morreram; spec 2 M1 a M7 morreram; spec 3 M1 a M8 morreram (M5 por erro do teste declarado com o controle verde); rc=0 nas três. Sem sobrevivente.
- ci: 5a4bdb8b261f717d4a28f25ccef991965aeef9b3 verde via 7b6657df79a8f84e12751d55f658a2a92388b4cb (diff só de pareceres; `gh pr checks 1195` do head: tudo pass, fora `bateria (espera parecer)`, pendente por falta deste parecer)

## Parecer anterior (68ba8c41)

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.272: 2,9 GB livres recusa, 3,1 libera (folga de 3 GB no total) | `test_pesado_livre.Livre.test_memoria_no_piso_mais_folga_admite_e_abaixo_espera`, `test_maquina.FilaPesada` (3,1 admite) | logo fora e logo dentro do limite | passou; vermelho na base |
| E1.272: piso do projeto maior vale (4 GB recusa 3,9, libera 4,1) | `test_pesado_livre.Livre.test_piso_do_projeto_maior_que_a_folga_continua_valendo`, `test_maquina.FilaPesada` (piso 4, há 3,1 espera) | piso acima da folga | passou; vermelho na base |
| E1.272: cgroup legível: memória = limite − uso, carga = aperto de cpu.stat, sem ler o /proc | `test_agentes_medida_cgroup`: `test_memoria_e_limite_menos_uso_sem_ler_o_servidor`, `test_aperto_e_nr_throttled_subindo_entre_duas_leituras`, `test_livre_exige_folga_de_3_gb_acima_do_piso` | sem leitura anterior; nr_throttled igual × subindo | passou; vermelho (API ausente) |
| E1.272: sem cgroup legível ou `memory.max` = max cai no /proc, com aviso de uma linha, uma só vez | `test_sem_cgroup_legivel_cai_no_proc`, `test_cgroup_sem_limite_de_memoria_cai_no_proc`, `test_aviso_sem_cgroup_uma_vez` | segunda chamada sem aviso; /proc simulado sem aviso | passou; vermelho |
| E1.272: raiz padrão /sys/fs/cgroup; simulado sem FORGE_CGROUP não lê o real | `test_raiz_padrao_e_sys_fs_cgroup`, `test_simulado_sem_forge_cgroup_nao_le_o_real` | n/a | passou; vermelho |

## Provas executadas
- Módulos afetados (um por vez, `python3 -m unittest`): `tests.test_agentes_medida_cgroup` 8 OK; `tests.test_pesado_livre` 10 OK; `tests.test_maquina.FilaPesada` 14 OK; `tests.test_piso_cgroup` 9 OK.
- `bin/forge-testes --vermelho 7a1469ee4860390d62eb76759f8387a9e68e558d --modulos test_agentes_medida_cgroup,test_pesado_livre` rc=0: `vermelho: base=7a1469ee4860 head=68ba8c417f14`; revertidos à base: changelog.d/v049-o7-medida-container.md, hooks/agentes.py, hooks/pesado.py; contagem: não prova (passa na base)=8 (testes antigos inalterados); prova (API ausente)=8; prova (asserção)=2 (os dois de limites de `test_pesado_livre`).
- `bin/forge-mutante tests/mutantes/v049-o7-medida-container.json` rc=0: M1 a M10 morreram (M3 por erro do teste declarado sob o mutante, com o controle verde). `--cobertura --base 7a1469ee4860390d62eb76759f8387a9e68e558d`: toda linha de guarda mudada de agentes.py tem mutante; a guarda removida de `medir` está isenta com motivo.
- Specs alteradas do v048: `v048-semaforo-livre.json` rc=0 (M1 a M8 morreram); `v048-piso-pelo-cgroup.json` rc=0 (M1, M2, M4 a M9, M11 a M13 morreram; M3 e M10 removidos com a guarda).
- Mutantes meus, à mão em `hooks/pesado.py`, restaurado depois: `max`→`min` morreu; `FOLGA_GB` 3,0→2,0 morreu; 3,0→4,0 morreu; `>=`→`>` sobreviveu (A1).
