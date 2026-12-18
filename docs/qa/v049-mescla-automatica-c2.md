---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: b855d9deab0fa9326f1d06d80171e2e6c3b40283
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c2 (E1.2721, PR 1585, RB3 e CA5/CA6 da lista de ataques da E1.2575)

afrouxamento real: não (o corte só acrescenta paradas ao `--disparo`; nenhuma guarda sai, sem opção o caminho manual não muda).

Reprovado por um mutante sobrevivente: a parada por falha na releitura do corpo do PR no instante do merge não tem teste (A1). O resto do RB3 está provado.

## Achados
- A1 (bloqueante) bin/forge-fechar:2623 · Sobrevive o mutante que tira o `|| die` da releitura do corpo (title,body) no passo 6: 31 testes verdes. Corpo ilegível vira texto vazio, o item marcado que pede afrouxa-regra não é visto e o merge segue (fail-open). Falta teste e mutante.
- A2 (recomendado) bin/forge-fechar:2620 · Sem o `|| die` da releitura do título nada cai: a falha vira cita vazio e a conferência para pela frase de afrouxa-regra, enganosa. Falta teste da frase "não reli o título"; mutante equivalente em efeito (para igual).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA5 (RB3): parecer-* virou failure depois do verde, mais novo, não mescla | `test_parecer_que_virou_failure_depois_da_elegibilidade_para` | status mais novo de um contexto | passou (cai na base) |
| CA5: status velho atrás do novo não conta | `test_status_velho_atras_do_novo_nao_conta` | ordem mais novo primeiro | passou |
| CA6 (RB3): rodada `queued` após a catraca verde para | `test_rodada_em_fila_no_instante_do_merge_para` | `queued` | passou (cai na base) |
| RB3: rodada `in_progress` para | `test_rodada_em_andamento_no_instante_do_merge_para` | `in_progress` | passou (cai na base) |
| RB3/CA6: rótulo aplicado depois da elegibilidade | `test_rotulo_aplicado_depois_da_elegibilidade_para` | rótulo | passou (cai na base) |
| RB3: título editado para citar afrouxa-regra | `test_titulo_editado_para_citar_afrouxa_regra_depois_da_elegibilidade_para` | título | passou |
| CA6: item marcado do corpo pede o rótulo e ele foi tirado | `test_rotulo_pedido_no_corpo_e_tirado_para` | corpo, item marcado | passou (cai na base) |
| RB3: corpo que só menciona o rótulo ou item desmarcado segue | `test_corpo_que_so_menciona_o_rotulo_segue` | sem falso positivo | passou |
| RB3: estado igual mescla | `test_estado_igual_no_instante_do_merge_mescla` | controle | passou |
| RB3 falha fechada: statuses no 3c | `test_leitura_dos_pareceres_que_falha_na_elegibilidade_para` | leitura com 502 | passou (cai na base) |
| RB3 falha fechada: statuses, rodadas, rótulos no merge | três testes `test_leitura_dos_..._no_instante_do_merge_para` | leitura com erro | passaram (caem na base) |
| RB3 falha fechada: título e corpo no merge | nenhum | leitura com erro | sem teste (A1, A2) |
| Sem `--disparo` nada é relido | `test_sem_o_disparo_nada_e_relido` | caminho manual | passou |

## Cenários e resultado real
- ci: sem linha `- ci:` num reprovado; leitura do `gh pr checks 1585` no head b855d9deab0f: todos os jobs verdes (suíte 1/10 a 10/10, instalação, catraca e conferência, mutação das specs do diff, teto de pulados); só `bateria (espera parecer)` pendente, o que espera o parecer.
- `bin/forge-testes --vermelho ce8233b255ea0b85267c656e8cd79b4b67614e3f --modulos test_fechar_automatico`: `contagem: não prova (passa na base)=21; prova (asserção)=10`; nenhum cai no head. Os 10 que provam são os de parada nova; os 21 são controles e testes herdados.
- `bin/forge-mutante tests/mutantes/v049-mescla-automatica-c2.json --processos 2` (`rev=b855d9deab0f`): 14 mutantes, todos `morreu` (guardas em bin/forge-fechar:2608, 2616 a 2618, 2622, 2624, 2625, 2628, 2629, 2656 e 2865). Sem sobrevivente nem sem veredito.
- `bin/forge-mutante --cobertura --base ce8233b2`: 14 linhas cobertas, nenhuma sem mutante. A lista cobre as condições, mas não as duas falhas de leitura de título e corpo (nenhuma é condição Python); mutantes à mão, `python3 -m unittest tests.test_fechar_automatico`: sem o `|| die` do corpo, 31 testes OK (A1); sem o do título, 31 OK (A2). Árvore restaurada depois de cada um.
- Janela de carga (cgroup sem `cpu.pressure`, uso o `cpu.stat`): usage_usec 148174315346 no início e 148589481002 no fim da rodada, sem throttling relevante.
- Sem tela, E2E nem rede real: acessibilidade não se aplica. Nenhuma sonda contra o GitHub real (declarado no corpo do PR): a forma de `commits/<sha>/statuses` segue a que `forge_pareceres.py` já lê.

## Fora do diff, anotado
- RB3 pede o status mais novo da `dona` em success; o corte compara com o lido no 3c (mudança, não valor) e não filtra a autoria do status. Cobre CA5 (o failure novo muda o par), mas não um parecer ausente nos dois instantes; o 3c e o passo 1 já exigem os pareceres, então não abri achado.
