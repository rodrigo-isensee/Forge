---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ready-espera-catraca
commit: 7fcee75af551c0f70dc4616b8b1077c03a821fc4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.362, PR 1207), rodada 1

Diff `32df55bf..7fcee75a`: `bin/forge-fechar` (`catraca_do_head`, `esperar_catraca_do_pronto`, bloco do rascunho no passo 6), testes, mutantes, fragmento do changelog. O `bin/forge-fechar` é o controle do merge na develop.

## Gatilhos
Gatilhos: controle do merge (forge-fechar, passo 6), fluxo de branches (R-FLUXO, R-MAIN), leitura de check-run exigido.

## Conferência
- CI: `gh pr checks 1207` no head 68974ee4 (7fcee75a mais os pareceres de review e QA, só docs): tudo em pass, pendente só `bateria (espera parecer)` (rc 8).
- Testes afetados rodados no head: `tests.test_fechar_ready_espera_catraca` e `tests.test_fechar_rascunho`, 9 OK.
- Catraca nova em success no head conferido: sim. `catraca_do_head` (bin/forge-fechar:1279-1284) lê os check-runs de `$remoto_sha` e aceita só o nome exato `catraca` com id maior que o lido antes do pronto; nome com sufixo (falta rótulo), `skipped`, `failure`, prazo esgotado e leitura que falha param sem merge (falha fechada). O `--match-head-commit` segue em `mesclar_direto` (:1240), sem mudança.
- Caminho novo de merge automático ou `--admin`: nenhum. O diff só acrescenta leituras (`gh api` GET) e espera; o único `gh pr merge` continua em `mesclar_direto`.
- Afrouxa: não. Antes, o merge saía logo depois do pronto; agora há uma espera a mais. As âncoras realinhadas em `tests/mutantes/lote-unico-032-l02.json` (guarda do pronto antes do merge) e `tests/mutantes/v048-fechar-rele-pr.json` (pronto só do rascunho; releitura só no pronto que falha) são equivalentes, e o `test_fechar_rascunho.py` só passa a tolerar leituras de check-runs entre o pronto e o merge.
- Corrida entre o pronto e o merge: aberta. Ver A1.

## Achados
- A1 (bloqueante) bin/forge-fechar:2450 · a espera da catraca do pronto (até --espera, 1800 s) fica depois da última releitura do PR (:2443-2444); base trocada ou 2.º PR do mesmo head nesse intervalo não para antes do merge, só depois dele (S1). Reler o PR e a base após a espera.

## Sondas
- S1 · teste FecharReadyEsperaCatraca com o gh falso trocando a base do PR para homolog (e main) na 2.ª leitura da catraca após o pronto · espera: para no passo 6 sem gh pr merge · obtido: gh pr merge melhoria/x --merge --match-head-commit enviado; só depois "consta MERGED na base homolog/main", rc 1

## Detalhe dos achados
**A1.** Evidência: `bin/forge-fechar:2442` diz que o PR e a base de `$alvo` são relidos "logo antes do merge" porque a espera dos checks pode ser longa; `ler_pr_antes_do_merge` (:2443) e `conferir_base_no_merge` (:2444) rodam antes do bloco novo, e `esperar_catraca_do_pronto` (:2450) abre até `--espera` segundos (padrão 1800, contados do pronto) antes de `mesclar_direto` (:2455), sem nova releitura. O `--match-head-commit` prende só o head; o merge sai pelo nome da branch, na base que o PR tiver naquele momento. O hook `parecer` não cobre: resolve a base sem rede, e o `gh pr merge` roda dentro do script.
Caminho de ataque: quem tem escrita no repositório (outra sessão de agente, a conta do bot, um token vazado) muda a base do PR para `main` ou `homolog`, ou abre um segundo PR do mesmo head, durante a espera. A mudança de base dispara o evento `edited`, que gera uma rodada nova da catraca (id maior que o de antes do pronto) e libera a espera. O merge sai na base nova, contra R-MAIN e R-FLUXO, e o passo 6 só acusa depois (:2466, "consta MERGED na base ..."), com o merge já feito. Antes deste PR, essa janela durava só a chamada do `gh pr ready`.
Severidade: média (precisa de escrita no repositório; o ruleset da base pode recusar o merge, mas a guarda do próprio controle, que é o que este passo promete, fica sem efeito).
Correção mínima: depois de `esperar_catraca_do_pronto`, e só quando `mesclado_por` está vazio, rodar de novo `ler_pr_antes_do_merge` e `conferir_base_no_merge` antes de `mesclar_direto`. Teste do ramo de falha: base trocada para `main` e para `homolog` durante a espera, e também `numero_por_nome` diferente de `pr_n`; nos três casos, para no passo 6 com `merges() == []`. Mutante que remove a releitura e morre. Esforço: P. Dono: o autor do E1.347.

Observação fora do delta, sem achado: `catraca_do_head` e `checks_do_head_verdes` (:1202) aceitam check-run pelo nome, sem conferir o app que o criou (a conferência do `catraca.yml` filtra `github-actions`). O padrão já existia e o ruleset da develop continua exigindo o check no merge; não muda com este PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes afetados e a sonda S1 (unittest com o gh falso do próprio teste, fora do repositório). Não houve varredura de segredos nem de workflow, porque o diff não toca segredo nem workflow.
