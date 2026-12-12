---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: 519becb3e2574b64c1a08980e5cfeff1f1d04d93
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 atalho-laco-supervisor (E1.1634, PR 1416)

- ci: 519becb3e2574b64c1a08980e5cfeff1f1d04d93 verde

Head conferido: `gh pr view 1416` deu `headRefOid` 519becb3e2574b64c1a08980e5cfeff1f1d04d93. Nenhum parecer de qa anterior da branch (`forge-check parecer delta` sem arquivo): 1.ª rodada, diff inteiro (README, fragmento, `scripts/jarvis`, `tests/test_sessao_automatica.py`).

## Achados
- A1 (recomendado) scripts/jarvis:116 · Mutante vivo: tirar `[[ "$espera" =~ ^[0-9]+$ ]] || espera=10` não derruba nenhum teste (a classe só usa 0). Sem a guarda, valor não numérico faz o `sleep` falhar e o `set -e` encerra o atalho.
- A2 (recomendado) scripts/jarvis:113 · Mutante vivo: tirar `[ -z "${TMUX:-}" ] ||` não derruba teste (o PATH do teste enxerga o tmux real). À mão, com PATH sem tmux, o script real roda 1 abertura e o mutante não. Cobrir no repositório com PATH sem tmux.

## Critério → teste → resultado
Sem especificação de UX; obrigação = brief 856 e proposta v0479 (seções 3.1 item 2 e 8, S1).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Saída 0, 1, 129 e 130 não reabre, sem linha no log | `test_saida_normal_ou_ctrl_c_fecha_sem_reabrir` | limite 128, 129 e 130 | passou |
| Saída 137 reabre com os mesmos argumentos (`--continue`) e registra uma linha por queda | `test_morte_por_sinal_reabre_com_continue_e_registra_a_queda` | formato da linha; projeto com espaço | passou |
| Teto de 3 reaberturas em 30 min, aviso e `teto` no log, sem saída do claude no log | `test_queda_repetida_para_no_teto_e_avisa` | 4.ª queda; 3 reaberturas | passou |
| `--sem-tmux` não supervisiona | `test_sem_tmux_nao_supervisiona` | opção | passou |
| Registro que falha não derruba o laço | `test_registro_que_falha_nao_derruba_o_laco` | pasta de estado inválida | passou |
| Tmux ausente; janela de 30 min vencendo (buracos declarados) | manual (ver abaixo) | PATH sem tmux; relógio simulado | passou à mão; sem teste no repositório |

## Cenários e resultado real
- `python3 -m unittest tests.test_sessao_automatica`: Ran 27 tests, OK; `AtalhoReabreNaQueda` 5 de 5 passam, sem carga paralela.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos tests.test_sessao_automatica`): `vermelho: base=8f45ded70ebd head=519becb3e257 módulos=test_sessao_automatica`; 3 provam por asserção (`test_morte_por_sinal...`, `test_queda_repetida...`, `test_registro_que_falha...`: H=ok, B=falha); `contagem: não prova (passa na base)=24; prova (asserção)=3`. Os dois testes de guarda negativa (saída normal/Ctrl+C e `--sem-tmux`) passam na base por natureza e caem sob os mutantes M1 a M4.
- Mutação à mão (`scripts/jarvis` restaurado por `git checkout` após cada uma; Shell sem spec do forge-mutante), só a classe `AtalhoReabreNaQueda`:
  - M1 `-lt 128` para `-lt 0`: morreu (4 falhas: saída 0 e 1, reabertura, registro).
  - M2 sem `= 129`: morreu (`test_saida_normal_ou_ctrl_c...` codigo=129).
  - M3 sem `= 130`: morreu (mesmo teste, codigo=130).
  - M4 sem `|| [ "$sem_tmux" = 1 ]`: morreu (`test_sem_tmux_nao_supervisiona`).
  - M5 teto `-ge 3` para `-ge 4`: morreu (`test_queda_repetida...`).
  - M6 janela `-lt 1800` para `-lt 0`: morreu, mas só por timeout de 60 s (ERROR, laço sem fim), não por asserção.
  - M7 sem `|| true` do registro: morreu (`test_registro_que_falha...`).
  - Lista do QA, além das 7 do autor: M8 (validação de `espera`) e M9 (`-z TMUX`) sobrevivem: A1 e A2.
- Buraco 1, tmux ausente (`TMUX` vazio, PATH com todos os utilitários menos o tmux, claude falso saindo com 137): rc=137, 1 abertura, sem laço (passou à mão); o mutante M9 muda isso.
- Buraco 2, janela de 30 min vencendo: `date +%s` falso que avança 2000 s por chamada, 6 quedas 137 e depois 0: rc=0, 7 aberturas, sem teto (passou). Com `-lt 99999999` no lugar de `-lt 1800` o mesmo teste falha (rc=137, 4 aberturas). O script aceita o relógio simulado pelo PATH; um teste no repositório é barato.
- AR-1: lista do autor tinha as 7 guardas do laço; ficaram duas condições sem mutante (A1, A2), registradas como recomendado porque Shell não tem spec nem `--cobertura`. AR-2: ramo de falha do registro tem teste de comportamento. AR-4: o teste fixa `TMUX`, `XDG_STATE_HOME`, `FORGE_JARVIS_ESPERA_TESTE` e usa `ambiente_limpo`; só o PATH deixa ver o tmux real (A2). AR-5: o diff não chama python.
- CI do head: todos os checks verdes fora `bateria (espera parecer)` (pendente, espera este parecer); suíte do CI em 10 partes, catraca e catraca (conferência) verdes.
- Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): início usage_usec 20109051252; fim usage_usec 20417106629 com nr_throttled 41656 e throttled_usec 2128757310 iguais antes e depois da última rodada da classe (sem estrangulamento nela). Rodadas de 1 a 5 s.
- Acessibilidade e E2E: n/a (script de shell, sem tela).
