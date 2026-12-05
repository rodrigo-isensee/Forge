---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-merge-rotulo
commit: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.489, PR 1223)

Rodada 1. O código revisado é o commit dd985ff7, base de668e08. O commit 9d7c9160, que veio depois, traz só o parecer do review.

## Gatilhos
Gatilhos: controle do merge (forge-fechar, passo 6), fluxo de branches (R-FLUXO, R-MAIN).

## Conferência
- ci: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5 verde
  Run 47525337016 (CI) em success no dd985ff7, junto com Catraca (47525336939) e Obsoletas (47525336953). O PR 1223 ainda está em rascunho.
- A1.2 (a janela da base): fechado. `esperar_merge_liberado` (bin/forge-fechar:2512) roda antes da releitura final, `ler_pr_antes_do_merge` (:2513) e `conferir_base_no_merge` (:2514), e as três vêm antes de `mesclar_direto` (:2519). Entre a última releitura e o merge fica só a chamada do merge, a mesma janela de antes do PR. O A1 do PR 1207 continua de pé: a espera do pronto também termina antes dessa releitura. Fora do rascunho, a releitura agora roda uma vez a mais. Testes: `test_base_anda_durante_a_espera_do_estado_rele_o_6a` (develop muda na 2.ª leitura e o fechamento para no 6a com `merges() == []`) e `test_rascunho_espera_o_estado_depois_do_pronto`. M7 é o mutante dessa ordem; M8 e M9 foram realinhados aos novos `de`, que existem no head.
- A1.1 (só CLEAN exato): o `case` casa a linha inteira, `"CLEAN $remoto_sha"` (:1322). BLOCKED e UNKNOWN esperam (:1323) e todo o resto para (:1324). Uma saída de duas linhas não casa (o `case` vê a linha inteira, com a quebra), e a mensagem neutraliza a quebra. Teste: `test_estado_fora_da_lista_para_sem_merge` (9 subTests).
- A1.3 (outro head ou outro PR): a leitura usa o `$pr_n` guardado e pega `headRefOid` no mesmo `--json`. Head diferente de `remoto_sha` para (:1319-1320). Depois disso, `ler_pr_antes_do_merge` relê o número do PR pelo nome da branch, e `--match-head-commit` prende o head. Teste: `test_clean_de_outro_head_para_sem_merge`.
- A1.4 (merge que se repete): o laço só tem leituras (GET) e `dormir`, e o merge fica fora dele. Uma recusa depois de CLEAN segue o caminho de hoje (lê o estado e para). Teste: `test_recusa_do_merge_apos_clean_nao_repete` (um merge, rc 1).
- A1.5 (estado desconhecido, falha, prazo): uma leitura que falha 3 vezes para e mostra o último estado lido. Prazo esgotado também para. Testes: `test_leitura_do_estado_que_falha_para_sem_merge` e `test_blocked_ate_o_fim_da_espera_para_sem_merge`.
- Ramo com `mesclado_por` preenchido (o pronto falhou e o PR já constava MERGED): pula a espera, as releituras e o merge. A conferência depois do merge continua checando head, base e commit de merge.
- Afrouxa: não. O PR só acrescenta leituras e paradas. Nenhuma checagem anterior saiu: as releituras que estavam no bloco do rascunho passaram para o bloco comum, que roda nos dois casos.
- Testes afetados no head: `tests.test_fechar_ready_espera_catraca` e `tests.test_fechar`, 134 OK (FORGE_SUITE_PROCS=1). Nenhum mutante rodou nesta máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff de668e08..dd985ff7, os testes afetados e a leitura do CI do PR. O PR não toca em segredo, workflow nem dependência.
