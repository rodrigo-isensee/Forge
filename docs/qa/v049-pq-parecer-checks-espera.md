---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pq-parecer-checks-espera
commit: 4625350a1f497db648c7d2dafa82e0d1554588d2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (PQ-PARECER-CHECKS-DE-ESPERA, PR 1353)

Etapa E1.1121, brief v049-qa-engineer-260, head 4625350a, base 319b4983. Primeira rodada. Cópia própria `/root/.forge-contrib/wt/v049-pq-parecer-checks-espera-qa-engineer`. Testes com `FORGE_SUITE_PROCS=1`, um por vez.

- ci: 4625350a1f497db648c7d2dafa82e0d1554588d2 verde

`gh pr checks 1353` no head 4625350a (o `headRefOid` do PR e o `headSha` do run `CI`): suíte 1 a 10, bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), instalação, teto de pulados, árvore já provada e catraca (conferência) em pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.

## Afrouxa regra? Não
O diff toca `bin/forge-check` (uma linha de texto gerado em `linha_do_ci_do_parecer`), `bin/forge-testes` (o módulo novo no mapa), os testes e o fragmento. O texto novo é o mesmo que o brief já pede em G3 (`FORA_DA_LINHA_DO_CI`, bin/forge-check:11226): concluídos e verdes fora dos três checks de espera, e "check pendente ou vermelho não aprova" ficou na linha. Nenhum check de verdade pendente passa: o que sai da conta são só os que esperam o parecer e o rótulo por construção, e o `rc=0` que nunca fechava foi retirado. A forma sem PR e a sem `gh` não mudaram. Pede o rótulo do dono só por tocar `bin/forge-check`.

## Critério → teste → resultado
| Critério (E1.1119) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com PR, o PQ não espera `rc=0` | `test_1_a_linha_do_ci_nao_espera_rc_0` (review e QA) | os dois portões de `PORTOES_QUE_LEEM_O_CI` | passou; cai na base |
| Cita as exclusões pela constante | `test_2_cita_as_exclusoes_da_constante` | constante trocada por mock muda a linha | passou; cai na base |
| Pendente ou vermelho não aprova | `test_3_check_pendente_ou_vermelho_nao_aprova` | texto de bloqueio mantido | passou; guarda (já passava na base) |
| Review = QA; sem PR e sem gh iguais | `test_4_review_e_qa_iguais_e_sem_pr_ou_sem_gh_como_antes` | `pr={}`, `pr=None`, segurança | passou; guarda |
| Asserção reescrita em `test_pre_envio_brief` | `Gerar.test_parecer_com_pr_so_aprova_com_o_ci_do_head_verde` | texto novo e bloqueio | passou; mata o mutante do `if pr:` da mp1311-pre-envio-fabrica |

## Provas rodadas
- `python3 -m unittest tests.test_pq_parecer_checks_espera`: 4 testes, OK.
- `python3 -m unittest tests.test_pre_envio_brief`: 38 testes, OK.
- Vermelho, `bin/forge-testes --vermelho 319b4983 --modulos test_pq_parecer_checks_espera` (rodado por mim): `vermelho: base=319b4983b190 head=4625350a1f49 módulos=test_pq_parecer_checks_espera (restrito por --modulos)`; reverteu à base `bin/forge-check`, `bin/forge-testes` e o fragmento; o primeiro e o segundo teste dão `H=ok · B=falha · prova (asserção)`; o terceiro e o quarto dão `não prova (passa na base)`, esperado (guardas do que não muda). Contagem: prova=2, não prova=2.
- `bin/forge-mutante tests/mutantes/v049-pq-parecer-checks-espera.json`: os 3 morreram: o que troca a espera por rc=0 (bin/forge-check:11242), o que tira a constante das exclusões (:11242) e o que tira o bloqueio de pendente ou vermelho (:11243). Uma linha de guarda mudada, três mutantes; a lista cobre o diff.
- `bin/forge-mutante tests/mutantes/mp1311-pre-envio-fabrica.json`: os 8 mutantes morreram, o de `if False:` no `if pr:` (bin/forge-check:11239) incluso, morto por `test_parecer_com_pr_so_aprova_com_o_ci_do_head_verde` com a asserção reescrita.
- A carga recusou a 1ª tentativa dos mutantes; esperei a carga baixar e rodei de novo, sem contornar.
