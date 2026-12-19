---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: 58322a9a904a1b37c5a66a0355b5af936970996e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c2 (E1.2726, PR 1585, rodada 2)

Revalidação por delta (`forge-check parecer delta`): `b855d9de..58322a9a`; no domínio, `bin/forge-fechar`, `tests/test_fechar.py` e `tests/test_fechar_automatico.py`. A rodada 1 fica no git.

Afrouxamento real: não. O delta só acrescenta paradas ao `--disparo` (a guarda do rascunho antes do `gh pr ready`, o `isDraft` relido em `reler_no_merge`) e alarga a parada das rodadas de `queued`/`in_progress` a todo status diferente de `completed`; nada sai, e sem a opção nada muda.

Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `bin/forge-fechar:2853-2855` para com `automatico=1` e `pre_rascunho=true` antes do `gh pr ready` (`:2860`), e `reler_no_merge` agora lê o `isDraft` (`:2621-2622`, falha fechada: qualquer valor diferente de `false` para; o `isDraft` é o 1.º campo, não se desloca com login vazio). Como o 3c já recusa rascunho (RB8), o `--disparo` nunca tem caso legítimo de `gh pr ready`, logo a guarda não corta caminho válido. A sonda S1 da rodada 1 virou `test_pr_que_volta_a_rascunho_antes_do_ready_para_sem_ready_nem_merge` (confere que não há `gh pr ready` nas chamadas) e a releitura tem `test_pr_que_volta_a_rascunho_no_instante_do_merge_para`; cada guarda tem mutante em `tests/mutantes/v049-mescla-automatica-c2-2.json`, morto no CI.
- A2 (recomendado): corrigido. `bin/forge-fechar:2617` filtra `$3 != "completed"`; teste com `waiting`, `pending` e `requested` e mutante que volta ao filtro antigo. Sem check-run nenhum, a linha vazia sai vazia e não para à toa (igual à base).

Conferido no delta sem achado: as releituras de título e corpo que falham param (`test_titulo_que_nao_se_rele_no_instante_do_merge_para`, `test_corpo_que_nao_se_rele_no_instante_do_merge_para`, com o ramo `falha_corpo` novo no harness de `tests/test_fechar.py`, que só acrescenta falha), cada uma com mutante `die`→`echo`. O A3 do review (lista do próximo corte) é documentação, fora do domínio deste parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `58322a9a`: todos os checks verdes (suíte 10/10, mutação das duas specs do diff, instalação), 5 pulados de push, só `bateria (espera parecer)` pendente, à espera deste parecer. Rodado localmente: `tests/test_fechar_automatico.py` (36 verdes). Ferramentas de varredura de segredos e de workflow ausentes do PATH (lacuna; o delta não toca workflow nem segredo).
