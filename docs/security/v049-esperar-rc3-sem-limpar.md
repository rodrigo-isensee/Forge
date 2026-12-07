---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-rc3-sem-limpar
commit: 2b1f62e13e57a59acee9b2871b27f390118bf2cd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-esperar-rc3-sem-limpar (PR 1287, E1.778)

Escopo: o delta `0577bd10...2b1f62e1` (6 arquivos: a receita do envio longo em `skills/esperar-estado/SKILL.md` e `envio-longo.md`, o mutante `tests/mutantes/pn5-espera-envio.json`, os testes `tests/test_esperar_estado.py` e `tests/test_forge.py`, o fragmento de changelog). Nenhum código de hook, script ou workflow muda.

## Gatilhos
Gatilhos: receita de envio que passa pelo hook `conformidade` (forma do `$?` ao lado de ação crítica, R-CONFORMIDADE), leitura do código de saída como prova de envio (R-VERIFY).

## Sondas

## Detalhe dos achados
Sem achado de segurança. O que foi conferido:

1. **Injeção pela receita nova.** `<envio> > <log> 2>&1; echo "rc=$?" >> <log>` (`skills/esperar-estado/SKILL.md:41`, `envio-longo.md:20`) só usa o `$?` entre aspas duplas, a forma já modelada pela emenda H1-1 da ADR 0011 (`hooks/_comum.py:1726`; testes `tests/test_hooks.py:3800`, classe `CodigoDeSaida`). Sonda local na `construcao_nao_modelada` do head: as duas formas novas (com e sem `TMPDIR=$(mktemp -d)`) dão `None`; a forma sem aspas `echo rc=$?` segue recusada (`'$?'`). O PR não toca o hook nem amplia o que ele aceita; o texto da skill passa a dizer "`$?` sem aspas", coerente com o hook. A mesma forma já está em `skills/qa-testing/comandos.md:20`.
2. **Falha lida como sucesso.** A troca de `&& echo rc=0 || echo rc=1` por `; echo "rc=$?"` preserva o código real do envio (o da última etapa do comando, como antes). `fim=rc=0` continua o único sucesso limpo; o 3 é dito sucesso só "do fechamento" (`SKILL.md:49`) e, no detalhe (`envio-longo.md:11-14`), só para o `forge-fechar ... --espera`, onde o 3 sai com o PR integrado (`bin/forge-fechar:2622`, `:2633`) e nunca junto do CI vermelho, que sai 5 antes (`bin/forge-fechar:2621`, `:2626-2628`). Pelo `git push`, o 3 do `pre-push` (espera de rótulo) chega como 1, pois o git devolve 1 em gancho que falha. Os testes novos rodam a linha da própria skill com um `git` falso: saída 3 dá `fim=rc=3` (`tests/test_esperar_estado.py:191`), e o texto não tem mais `echo rc=1` fixo (`:201`).
3. **Falsificação do `rc=` no log.** O laço pega a primeira linha `^rc=` do log; procurei em `.githooks/`, `bin/`, `hooks/` e `scripts/` saída que comece com `rc=` e não há (a de `bin/forge-fechar:159` vai a uma variável, não à saída). Fora do delta e sem caminho realista; sem achado.

Nota de completude (não é de segurança, vai ao `tech-lead`): a lista de códigos em `envio-longo.md:12-14` não cita o 5 (integrado, CI da develop não verde) nem 129/130/143 (morto por sinal); a regra geral da `SKILL.md:49` ("outro `fim=rc=<n>`, leia o log") cobre esses casos, sem leitura como sucesso.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática, sonda local no analisador do hook do head, `tests.test_esperar_estado` (20 testes OK) e `tests.test_forge.TmpdirComRecuo` (OK) na cópia de revisão. A suíte inteira vale pelo CI do PR. Varredura de segredos não se aplica (o delta é texto de receita e teste, sem credencial).
