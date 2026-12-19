---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-base-atual
commit: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-brief-base-atual (E1.2982, BRIEF-BASE-ATUAL-CONFERIDO)

O código e os testes da entrega passam na minha conferência; o parecer sai reprovado só porque o CI do head não está verde (A1), sem defeito do diff. Na volta basta o CI verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `brief gerar --branch` recusa (rc 1) com `origin/<base>` local atrasado e manda `git fetch`; depois do fetch grava a ponta | `BaseShaDoBrief.test_origin_local_sem_fetch_recusa_e_com_fetch_grava_a_ponta` | local = remoto menos 1 commit; sem `Base-sha` na saída | passou; cai na base 02bf98c0 |
| Base apagada no remoto recusa, "remoto em nenhum" | `test_base_apagada_no_remoto_recusa` | remoto vazio | passou; cai na base |
| Sem rede só avisa, rc 0, grava o do último fetch (não trava) | `test_sem_rede_avisa_e_grava_o_do_ultimo_fetch` | origin inalcançável | passou; cai na base |
| Repositório do código (`refs/heads/`) não compara com o remoto | `test_base_por_refs_heads_nao_compara_com_o_remoto` | `da_base` diferente de `refs/remotes/origin/` | passou; cai na base (erro: função inexistente) |
| Sem `--branch` não confere | os 6 testes anteriores de `BaseShaDoBrief` | `branch` vazio | passou |

## Execução
- `python3 -m unittest tests.test_forge.BaseShaDoBrief` no head: `Ran 10 tests ... OK`.
- Vermelho: `bin/forge-testes --vermelho` do módulo inteiro (`test_forge`) não terminou no prazo (máquina com load1/nproc acima de 1). Prova alternativa à mão, cópia do head com o `bin/forge-check` de `origin/develop`: `Ran 10 tests ... FAILED (failures=3, errors=1)`; os 4 testes novos caem, os 6 antigos passam.
- Mutação: `bin/forge-mutante` local recusou por carga (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00`), sem execução. Vale o CI do head: `mutação (specs do diff)` das duas specs pass (26 s e 18 s) e `mutação (lista das specs)` pass. `forge-mutante --cobertura --base origin/develop`: as 5 linhas de guarda mudadas (11597, 11600, 11603, 11604, 12180) têm mutante declarado (B1 a B9).
- Sem rede e repositório sem remoto: a recusa não os trava (testes 3 e 4); `ls-remote` com prazo vencido cai em "não conferido" (`remoto_da_branch`, `TimeoutExpired`), só aviso.
- Afrouxamento real: não. O diff só acrescenta (158 inserções, 0 remoções); nenhuma regra, invariante ou teste removido.
- Janela de carga: o cgroup não expõe `cpu.pressure`; `cpu.stat` lido; loadavg do nó entre 3 e 9 em 4 CPUs (máquina carregada); nenhuma medição de velocidade neste parecer.

## CI do head (`gh pr checks 1602`, run 50532108868)
Falhou `suíte (python 3.12, parte 3/10)`: `test_hooks.Hooks.test_muitos_heredocs_recusam_dentro_do_orcamento`, `AssertionError: 3.000082 not less than 3.0 (3.35 s de parede, 3.00 s de CPU)`. É teste de orçamento de CPU do hook, fora do diff (o diff não toca hooks): falha de infraestrutura (runner carregado, 0,00008 s acima do teto). O check `bateria` falhou por consequência. Os demais passam, mutação inclusa.

## Achados
- A1 (bloqueante) tests/test_hooks.py:1 · o CI do head fc43e68e não está verde (suíte 3/10, orçamento de CPU de 3,00 s estourado por 0,00008 s, fora do diff); sem `ci: verde` o aprovado é recusado. Rerun do job falho com este motivo; o código da entrega não tem defeito achado.
