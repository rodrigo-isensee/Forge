---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ready-espera-catraca
commit: 6772d1e5fb200b5f45f0be63904ab43febbaeeff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.372, PR 1207), rodada 2

Revalidação por delta. A rodada 1 (reprovado no 7fcee75a, A1 bloqueante) fica no git, no commit 87a4044e.

## Gatilhos
Gatilhos: controle do merge (forge-fechar, passo 6), fluxo de branches (R-FLUXO, R-MAIN), leitura de check-run exigido.

## Delta lido
`forge-check parecer delta` no intervalo 7fcee75a..6772d1e5, sem o que veio da develop. No domínio: `bin/forge-fechar` (3 linhas a mais no passo 6), `tests/test_fechar_ready_espera_catraca.py` (4 testes novos e o gh falso que muda o estado na leitura n), `tests/test_fechar_rascunho.py` (passa a aceitar `gh pr view` entre o pronto e o merge). Os mutantes M8 e M9 ficam fora do domínio, mas foram lidos porque guardam a correção.

## Conferência
- A1: fechado. Depois de `esperar_catraca_do_pronto` (bin/forge-fechar:2450), `ler_pr_antes_do_merge` (:2452) relê base, head, fork, estado e o número pelo nome, e `conferir_base_no_merge` (:2453) relê a develop no servidor. As duas rodam antes de `mesclar_direto` (:2458). Entre a última releitura e o merge fica só a chamada do merge, a mesma janela que já existia antes deste PR. Não há janela nova.
- A sonda S1 virou teste: base trocada para homolog, base trocada para main, 2.º PR do mesmo head e develop que andou, todos durante a espera. Nos 4 casos o fechamento para depois da espera com `merges() == []`. Sonda local: com as duas releituras removidas, os 4 falham (4 FAIL em 10); com elas, passam. M8 (sem `ler_pr_antes_do_merge`) e M9 (sem `conferir_base_no_merge`) apontam para esses testes.
- Ramo com `mesclado_por` preenchido (o pronto falhou e o PR já constava MERGED): pula as releituras e o merge, e a conferência depois do merge (:2467-2470) continua checando head e base. Nada muda em relação à rodada 1.
- `tests/test_fechar_rascunho.py`: a tolerância nova filtra só `gh pr view` e continua exigindo que o próximo comando seja o `gh pr merge` com `--match-head-commit` do sha conferido. Não esconde nenhum merge.
- Afrouxa: não. O delta só acrescenta leituras (GET) e paradas.
- Testes afetados no head: `tests.test_fechar_ready_espera_catraca` e `tests.test_fechar_rascunho`, 13 OK. CI do PR 1207 no 6772d1e5: tudo em pass, pendente só `bateria (espera parecer)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, testes afetados e a sonda de remoção numa cópia em $TMPDIR. O delta não mexe em segredo nem em workflow.
