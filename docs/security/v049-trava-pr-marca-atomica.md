---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-trava-pr-marca-atomica
commit: 54912ba914e0e4363c4732d05170b224d1026db9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049, marca atômica do gh falso da trava do PR (PR 1459, E1.2013)

Diff lido: a516d1ea..54912ba9, `tests/test_fechar_trava_pr.py:35` (o `GH_PRESO_NO_MERGE` grava o `$PPID` em `merge_preso_ppid.tmp` e o renomeia para `merge_preso_ppid`) e o fragmento `changelog.d/v049-trava-pr-marca-atomica.md`. O head remoto 87704596 só soma os pareceres de review e QA. Nenhum código de produção, workflow, hook ou controle do Forge mudou.

- ci: 54912ba914e0e4363c4732d05170b224d1026db9 verde

## Achados

## Sondas

## Gatilhos
Gatilhos: nenhum no delta (só o gh falso de um teste da trava do `bin/forge-fechar`, que roda na pasta temporária do teste).

## Detalhe dos achados
Sem achado. O temporário e o destino ficam no `$ESTADO` da pasta temporária do próprio teste, criado e apagado por ele; nenhum dado vem de fora nem cruza fronteira de confiança. O `mv` no mesmo diretório é renomeação atômica, então quem espera a marca (`tests/test_fechar_trava_pr.py:190-194`) não a lê vazia, e o teste continua provando o A1/S1 da trava (TERM ao pai espera o filho preso no `gh pr merge`). O `mv` falso (`MV_FALSO`) só é posto no PATH pelos testes que chamam `mv_falso`, e mesmo nele o destino `merge_preso_ppid` não casa com `*.morta.*`: a renomeação da marca não muda de sentido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e o teste alterado rodado aqui no código de 54912ba9 (`test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho`: 1 teste, OK); a suíte inteira vale pelo CI verde do head.
