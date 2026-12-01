---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-teto-jarvis
commit: da126812a1b9fe33884ba7d54000af17341def31
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: vigia avisa o teto de leituras e comandos do Jarvis (PR 1083, E14.907, JARVIS-SO-COORDENA)

- ci: da126812a1b9fe33884ba7d54000af17341def31 verde

Escopo: só o diff contra a develop (`hooks/vigia.py`, `tests/test_vigia_teto_jarvis.py`, 2 specs de mutantes, fragmento de changelog), 1ª rodada, no `Revisar-sha`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Acima de 15 leituras (Read, Grep, Glob) avisa com as contagens | test_leituras_acima_do_teto_avisam_com_as_contagens | 16 = logo acima; soma das 3 ferramentas; registro em violacoes.jsonl | passou |
| Acima de 15 comandos avisa | test_comandos_acima_do_teto_avisam | 16 Bash | passou |
| No teto (15/15) não avisa; Agent e Edit não contam | test_no_teto_nao_avisa | 15 exato | passou |
| Só a chamada conta, não o resultado; linha quebrada ou fora da forma ignorada | test_so_a_chamada_conta_e_nao_o_resultado | JSON inválido, lista, content nulo | passou |
| Só a sessão do Jarvis | test_outra_sessao_nao_avisa | outro agente e sem agente | passou |
| Só no Stop | test_subagent_stop_nao_avisa | SubagentStop | passou |
| Cada turno conta do zero | test_cada_turno_conta_do_zero | turno seguinte | passou |
| Só aviso, nunca bloqueio, ao dono | test_aviso_ao_dono_sem_bloqueio | sem `decision`; systemMessage com contagens | passou |

## Evidência
- Módulo: `python3 -m unittest tests.test_vigia_teto_jarvis` verde (8 casos).
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos tests.test_vigia_teto_jarvis`:
  `vermelho: base=e83f64032cd9 head=da126812a1b9 módulos=test_vigia_teto_jarvis`; revertidos à base: hooks/vigia.py e o fragmento. Contagem: prova (asserção)=3; prova (exceção)=1; não prova (passa na base)=4. Os 4 que passam na base são guardas negativas (não avisa no teto, outra sessão, SubagentStop, só a chamada); cada um é provado pelos mutantes M1, M3, M4, M8, M9, abaixo.
- Cobertura de mutantes: `forge-mutante --cobertura --base e83f64032cd9` lista as 8 linhas de guarda (406-411, 418, 535), todas cobertas por mutante declarado (M1 a M9); nenhuma sem mutante.
- `bin/forge-mutante` das duas specs (9 mutantes):
```
forge-mutante: pedido=v048-vigia-teto-jarvis rev=da126812a1b9 spec=222a2fe2... spec=6d12f2c1...
M1 morreu · vigia.py:535 | M2 morreu · :418 | M3 morreu · :418 (erro) | M4 morreu · :409
M5 morreu · :406 (erro) | M6 morreu · :407 (erro) | M7 morreu · :408 (erro) | M8 morreu · :410 | M9 morreu · :411
```
  Sobreviventes: 0. M3 morre por NameError (`comandos` não existe), não pela fronteira; conferi à mão os mutantes de fronteira reais (`<` nos dois, só em leituras, só em comandos, na linha 418): os três derrubam 2 testes. A fronteira está protegida de verdade.
- CI: `gh pr checks 1083` no head: suíte 5/5, passos, pareceres, python 3.14, instalação, catraca (conferência) e verificações longas passam; só `bateria (espera parecer)` pendente, que espera este parecer.
- Cópia limpa após as conferências manuais (`git status` sem alterações).

## Achados
- A1 (recomendado) tests/mutantes/v048-vigia-teto-jarvis.json:44 · M3 usa `comandos`, nome inexistente (o certo é `do_bash`): morre por NameError e não prova a fronteira `<`; corrigir o `para` para o mutante real.
