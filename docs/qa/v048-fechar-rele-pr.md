---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr
commit: 5c3b1078c7cf3376dd96547535717fc2118b3491
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-fechar-rele-pr (PR 997, E14.260)

- ci: 5c3b1078c7cf3376dd96547535717fc2118b3491 verde

Run 46244626979 do 5c3b1078: suíte 1 a 5 de 5, instalação, bateria (passos, pareceres, verificações longas, python 3.14), árvore já provada, teto de pulados, todos success.

Escopo: o passo 6 do `bin/forge-fechar` relê `isDraft,state,mergedBy` quando o comando de marcar pronto falha (`reler_apos_ready`). Sem especificação de UX (correção de controle); as obrigações vêm do brief e do comentário da função: MERGED segue sem novo merge e diz quem mesclou, aberto e pronto segue, o resto e a leitura que falha param.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| MERGED após erro no ready: sem novo merge, registra quem mesclou | `ReleituraAposReady.test_ready_que_falha_com_o_pr_ja_merged_segue_sem_merge_e_diz_quem_mesclou` | zero chamadas de merge; uma só releitura | passou |
| aberto e pronto após erro no ready: segue ao merge | `test_ready_que_falha_mas_marcou_segue_para_o_merge` | exatamente 1 merge | passou |
| ainda rascunho: para | `test_ready_que_falha_com_o_pr_ainda_rascunho_para` | rascunho true com OPEN | passou |
| outro estado (CLOSED): para | `test_ready_que_falha_com_o_pr_fechado_e_pronto_para` | CLOSED com isDraft false | passou |
| releitura falha: para com mensagem própria | `test_releitura_que_falha_para` | 3 tentativas de `ler` | passou |
| ready que passa não relê | `test_ready_que_passa_nao_rele` | zero releituras | passou |
| PR que já não é rascunho não chama o ready | `test_pr_que_nao_e_rascunho_nao_chama_o_ready` | zero chamadas de ready | passou |

## Cenários e resultado real
- Vermelho antes do verde (rodado por mim): `forge-testes --vermelho origin/develop --modulos tests.test_forge_fechar` saiu rc=0.
  `vermelho: base=a25d07abb9cf head=5c3b1078c7cf módulos=test_forge_fechar (restrito por --modulos)`; 5 provas por asserção (merged, marcou, rascunho, fechado, releitura que falha); os 2 testes de não regressão (`ready_que_passa_nao_rele`, `pr_que_nao_e_rascunho_nao_chama_o_ready`) passam na base por desenho e são guardados pelos mutantes RP2 e RP1.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-fechar-rele-pr.json`, rc=0): RP1 a RP8 todos `morreu`, linhas 2086, 2086, 2089, 1081, 1083, 1088, 1088, 1085. `tests/mutantes/lote-unico-032-l02.json` (M3 realinhado), rc=0: M1 a M4 `morreu`.
- Lista de mutantes contra o diff: toda linha de guarda mudada tem mutante (2086 ready, 2089 pula merge, 1081 releitura falha, 1083 MERGED, 1088 aberto e pronto, 1085 retorno). `--cobertura --base a25d07ab` sai `não coberto: bin/forge-fechar` (shell, esperado) e `spec editada` para a l02 (M3 mudado de propósito, e ele mata).
- Rodada local de `tests.test_forge_fechar` verde no head; a suíte inteira é a do CI acima.
- Os commits seguintes ao head (`051f3a7c`, `dc9fd1bd`) só tocam `docs/security/` e `docs/reviews/`.
