---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: ff0b3a560642e40d84321be65f1063b7fb28dba5
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 atalho-laco-supervisor (E1.1634, PR 1416), rodada 2: delta 519becb3..ff0b3a56

- ci: ff0b3a560642e40d84321be65f1063b7fb28dba5 verde

Rodada 1 (aprovada em 519becb3, parecer eff3223e) deixou A1 e A2 recomendados (espera não numérica; PATH sem tmux). `forge-check parecer delta` listou no domínio: `scripts/jarvis` (1 linha, 119: `[[:space:]]` para `[[:space:][:cntrl:]]`), `tests/mutantes/v049-atalho-laco-supervisor.json` e `tests/test_sessao_automatica.py`. O head remoto da branch é 2a2b7ea4 (parecer de review sobre o ff0b3a56, sem código); o commit revisado é ff0b3a56. CI do ff0b3a56: todos os check-runs success ou skipped (os de push na develop), sem pendente.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A2: fora do tmux e sem tmux instalado não supervisiona | `test_fora_do_tmux_e_sem_tmux_instalado_nao_supervisiona` | PATH sem tmux (pasta só de links, sem tmux) | passou; L1 mata |
| A1: espera não inteira volta aos 10 s | `test_espera_que_nao_e_inteiro_volta_aos_10_s` | vazio, texto, negativo, `1e9`, injeção `5 ; true` | passou; L2 mata |
| Janela de 30 min vencida libera reaberturas | `test_janela_de_30_min_vencida_libera_novas_reaberturas` | 1500 s (teto) e 6000 s (reabre), `date` falso | passou; L5 mata |
| Borda 128 reabre | `test_morte_por_sinal_reabre_...` (128 e 137) | 128 | passou; L4 mata |
| Caractere de controle no nome não chega cru ao quedas.log | `test_nome_com_caractere_de_controle_nao_chega_cru_ao_registro` | ESC e TAB | passou; L3 mata |
| Teto de 3 reaberturas | `test_queda_repetida_para_no_teto_e_avisa` | 4.ª queda | passou; L6 mata |

## Cenários e resultado real
- `python3 -m unittest tests.test_sessao_automatica` em ff0b3a56: Ran 31 tests, OK (13 s); `AtalhoReabreNaQueda` inteira passa.
- Vermelho (`bin/forge-testes --vermelho 519becb3 --modulos tests.test_sessao_automatica`): `vermelho: base=519becb3e257 head=ff0b3a560642 módulos=test_sessao_automatica (restrito por --modulos)`; `contagem: não prova (passa na base)=30; prova (asserção)=1`. O que prova: `test_nome_com_caractere_de_controle_nao_chega_cru_ao_registro` (H=ok, B=falha), o único teste que cobre a única linha de código mudada. Os demais do delta cobrem comportamento que o código da base já tinha (buracos de teste, A1 e A2) e passam na base por natureza; a prova deles é a morte dos mutantes.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-atalho-laco-supervisor.json --base 519becb3` recusou: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Rodei então os 6 mutantes da spec um por vez, à mão, aplicando `de` para `para` (contagem de `de` = 1 em cada) em `scripts/jarvis`, com `git checkout` após cada um, só o teste que a spec nomeia: L1 morreu (failures=1), L2 morreu (failures=4), L3 morreu (failures=1), L4 morreu (failures=1), L5 morreu (failures=1), L6 morreu (failures=1); todos por asserção, sem timeout; árvore limpa depois. Não substitui a saída oficial do `forge-mutante` (sem linha `base=` nesta rodada).
- Conferência da spec contra o delta: a 1 linha de código mudada (119) tem mutante (L3); as guardas 113, 116, 124, 127 e 130 têm L1, L2, L4, L5, L6. Faltam na spec as guardas 129, 130 (saída) e `|| true` do registro; foram mortas à mão na rodada 1 (M2, M3, M7) e seus testes seguem no head. Não bloqueia.
- AR-1: a spec cobre agora as condições vivas da rodada 1 (A1, A2). AR-2: o ramo de falha do registro segue com teste de comportamento. AR-4: o teste novo fixa PATH, `TMUX` e a espera; `sleep` e `date` são falsos no PATH do teste, sem tocar o relógio real. AR-5: o diff não chama python.
- Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): início usage_usec 30532744470; fim usage_usec 30715855723, nr_throttled 60622, throttled_usec 3151842935. O semáforo da máquina marcou 1.00 contra o teto 0.75 nos mutantes, por isso a rodada manual.
- Acessibilidade e E2E: n/a (script de shell, sem tela).
