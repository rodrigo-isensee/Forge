---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-ligar
commit: 055acd420e7a27082e274f41f6cb9da457352936
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3045, PR 1613, AGENTE-PRESO-ESPERANDO-SHELL P1d)

1ª rodada, código 055acd42 contra a develop 9fc80bf2: 2 commits, 6 arquivos, 63+/7-. Li o diff inteiro e o `hooks/segundo_plano.py` que ele liga (comportamento já revisado no P1c, `docs/security/v049-agente-preso-shell.md`; aqui, só o registro e o que ele ativa). Depois do Revisar-sha a branch só ganhou o parecer de review (`docs/reviews/`), sem código.

- ci: 055acd420e7a27082e274f41f6cb9da457352936 verde

## Gatilhos
Gatilhos: hook de guarda (controle protegido em hooks/hooks.json, decide a entrega do subagente e lê dado externo do Claude Code)

## Achados
- A1 (recomendado) hooks/hooks.json:36 · não explorável: sem o despacho do PreToolUse no SubagentHandback o hook só fica inerte, nada abre; nenhum transcript local registra hook nessa ferramenta e o CLI não roda sem rede; provar no 1º uso pelo hookName PreToolUse:SubagentHandback no transcript

## Sondas

## Detalhe dos achados
**Vermelho contra a base (provado).** Cópia da árvore do head com o `hooks/hooks.json` da 9fc80bf2: `python3 -m unittest tests.test_hooks_json_segundo_plano` dá `FAILED (failures=1, errors=1)`; no head, 3 testes OK. `tests.test_hook_segundo_plano` e o teste novo juntos no head: 39 testes, OK.

**O hook de fato chamado.** Provado o que se prova aqui: a linha do `hooks/hooks.json:36-46` (`python3 -s -E ${CLAUDE_PLUGIN_ROOT}/hooks/segundo_plano.py`), rodada literal com um evento PreToolUse de `SubagentHandback` que aponta para o transcript real desta sessão (agente com um shell em segundo plano já terminado), sai rc=0 sem linha no erros.log, ou seja, decidiu e não caiu em dúvida. Sobre os mesmos bytes, `lancados` acha o shell e o dá por terminado (`[]`); sem a linha da notificação de término, devolve o id como vivo. Os campos que o hook lê batem com os que o Claude Code grava hoje. Não provado: que o Claude Code dispara o PreToolUse para o `SubagentHandback`. Nenhum transcript em `~/.claude/projects` traz `hookName` `PreToolUse:SubagentHandback` (nunca houve hook nessa ferramenta) e o CLI não roda sem a API. É o A1: lacuna de prova, não de segurança. Se o despacho não existir, o hook só não age e a entrega segue como na develop. Correção mínima: no primeiro uso depois do merge, o Jarvis confere o `hookName` no transcript de um subagente. Esforço P. Dono: tech-lead.

**Superfície do registro.** O matcher `SubagentHandback` casa só essa ferramenta (`tests/test_hooks_json_segundo_plano.py` confere em `fullmatch` contra Bash, Agent, SendMessage, Write e Task), e nenhum outro matcher do PreToolUse casa com ela. A forma `-s -E` é a dos vizinhos: `-I` cortaria o import de `_comum` da pasta do script, então o AR-5 não se aplica. Timeout de 10 s acima do prazo de 2 s da leitura; se o processo morre, a saída não é 2 e a entrega passa (falha aberta, como no P1c). O hook lê só o transcript do próprio agente, com a checagem de caminho e de link (`hooks/segundo_plano.py:40-71`), e grava só ids de shell no erros.log. Não há rede, segredo, dependência nem workflow.

**Afrouxamento real: não há.** Em relação à develop, o PR só acrescenta uma recusa nova (R-TETO) na entrega. A válvula do P1c passa a valer, mas só limita essa recusa nova, que antes não existia. Em `tests/test_hooks.py:1598-1599`, sai a exceção `FORA_DO_HOOKS_JSON` e o `assertEqual` passa a comparar o conjunto inteiro, o que deixa o teste mais estrito. `bin/forge-testes:267,270` só acrescenta o teste novo ao mapa. Forjar a notificação no transcript não rende ao agente mais do que a válvula já dá.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do hook, o teste novo contra a base, a linha do hooks.json rodada sobre um transcript real, CI do Revisar-sha (23 sucessos, 5 pulados). Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna); o delta não traz segredo, dependência nem workflow. Achados recorrentes AR-1 a AR-16 conferidos: nenhum alcança o diff.
