---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-carga-sem-razao-acumulada
commit: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-carga-sem-razao-acumulada (E1.1226, PR 1369)

- ci: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5 verde

Leitura dos check-runs do próprio sha pelo `gh api repos/<repo>/commits/<sha>/check-runs`: todos concluídos e verdes, fora `bateria (pareceres)`, `bateria` e `catraca` (o brief os deixa fora). O sha tem duas execuções de `catraca` e de `catraca (conferência)` (uma `failure`, uma `success`); a catraca espera o parecer ou o rótulo.

## Critério → teste → resultado
O pedido não traz `CA-n` próprios; as obrigações são os ataques A1 a A6 do PR (defeito DEFEITO-MUTANTE-CARGA-ACUMULADA).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 carga real segue recusando | `test_sem_base_a_razao_de_estrangulamento_pesa` (4.0 e `pesado.livre` falso) | nr_throttled que sobe entre os instantes | passou |
| A2 razão acumulada alta sem subida não prende | `test_sem_base_a_razao_acumulada_alta_sem_subida_nao_estrangula` | 620/1000 acumulado, períodos andam e o aperto não | passou; vermelho na base |
| A3 cpu.stat ilegível é None, nunca 0 | `test_sem_nr_throttled_avisa_uma_linha_e_nao_mede_a_carga` (1.º instante), `test_sem_base_cpu_stat_ilegivel_no_segundo_instante_nao_mede` (2.º) | arquivo some ou sem campo | passou; o do 2.º instante vermelho na base |
| A4 base válida não espera | `test_com_base_valida_nao_espera_o_segundo_instante`, `test_aperto_vale_em_processo_novo_pela_leitura_gravada`, `test_leitura_gravada_velha_nao_serve_de_base` | base com menos de 60 s e com mais de 60 s | passou |
| A5 prazo dos hooks | leitura do código (abaixo) | 1 s contra 8 s e 10 s | conferido |
| A6 trava de memória igual | `test_livre_exige_folga_de_4_gb_no_total`, `test_fronteira_exata_3_gb_e_piso_exato_admitem`, `test_com_4_5_gb_livres_a_folga_e_4_e_nao_6`, `test_fronteira_da_folga_3_gb_livres_com_bytes_inteiros` | folga de 4 GB e piso exato | passou |

## Conferências pedidas
- Recusa por carga real e trava de memória: o diff de `hooks/agentes.py` só toca a fonte da carga de CPU sem base; `limites_do_cgroup`, `livre` e `medir` (memória e `float(cpus) if apertou else 0.0`) não mudam. Os 21 testes de `tests/test_agentes_medida_cgroup.py` passam no head.
- `cpu.stat` ilegível segue None: os dois `except (OSError, ValueError, IndexError, KeyError)` devolvem `None` (o do 2.º instante é o mutante CSR-M2, que morreu).
- Prazo: a espera é `CPU_INTERVALO_S = 1.0`, uma vez por processo e só sem base válida; depois dela `_THROTTLED` e `cpu-anterior.json` guardam o instante e a 2.ª `medir` do processo não espera. Os chamadores (`pesado.livre` e `tem_folga`, `forge-mutante`, `forge-check`, `forge-status`) têm 8 s internos no hook `agentes` e 10 s ou 300 s no `hooks.json`; 1 s cabe.
- M5 e M8 refeitos de `v049-o7-medida-container.json` seguem provando o mesmo (mortos abaixo). M3 e M5 do `-3` saíram com a razão, e a condição apagada tem isenção com motivo.

## Vermelho antes do verde
```
vermelho: base=9e5c478d2440 head=b6581bbfb424 módulos=test_agentes_medida_cgroup (restrito por --modulos)
revertidos à base: changelog.d/v049-carga-sem-razao-acumulada.md, hooks/agentes.py
test_sem_base_a_razao_acumulada_alta_sem_subida_nao_estrangula · H=ok · B=falha · prova (asserção)
test_sem_base_cpu_stat_ilegivel_no_segundo_instante_nao_mede · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=19; prova (asserção)=2
```
`test_com_base_valida_nao_espera_o_segundo_instante` passa na base por construção (guarda de não regressão de A4).

## Mutantes
`forge-mutante` nas specs `v049-carga-sem-razao-acumulada.json` e `v049-o7-medida-container.json` recusou pela carga da máquina (`o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75`), sem executar nada, e não há log do autor para os mutantes novos. Em vez disso apliquei à mão, em cópia descartável, o `de` para `para` de cada mutante e rodei os testes declarados (cada `de` casou 1 vez):
```
CSR-M1 morreu (erro: antes None; o controle verde passa os 21 testes)
CSR-M2 morreu (falha)
CSR-M3 morreu (falha)
M5     morreu (falha)
M8     morreu (falha)
```
Sem sobrevivente. Não é a saída do `forge-mutante`: a rodada oficial pela ferramenta fica como lacuna, por causa da carga real da máquina (coerente com A1).
`forge-mutante --cobertura --base 9e5c478d…`: só a isenção declarada de `atual / periodos >= CPU_RAZAO` (código removido); nenhuma condição mudada sem mutante.

## Janela de carga
Cgroup (`cpu.stat`; este cgroup não tem `cpu.pressure` lido aqui), no início da rodada: `nr_periods 272466`, `nr_throttled 95349`. O load do nó (`/proc/loadavg`, só contexto) ia de 8,36 a 6,09. Os testes de unidade são simulados e não dependem da carga.
