---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-ligar
commit: 055acd420e7a27082e274f41f6cb9da457352936
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3043, PR 1613, AGENTE-PRESO-ESPERANDO-SHELL P1d)

Diff revisado: `9fc80bf2..055acd42`, 2 commits, 6 arquivos, 63+/7-. Código: o bloco do `hooks/hooks.json` (15 linhas de JSON e a frase da `description`), 2 entradas no mapa de `bin/forge-testes` e uma linha da docstring de `hooks/segundo_plano.py`; o resto é teste e changelog. Dentro do teto H1.

## Achados
- A1 (recomendado) hooks/hooks.json:35 · a E1.3027 marcava o bloco como trecho do dono (o dono aplica); o autor o aplicou e a E1.3040 registra isso como decisão do time; diga no texto do PR que o bloco do hooks.json espera o ok do dono antes do merge
- A2 (recomendado) tests/test_hooks.py:1599 · o assertIn de segundo_plano repete o que o assertEqual da linha acima já garante (as fixtures têm o hook); serve de mensagem clara, pode sair numa limpeza futura

## Sondas

## Parecer
Aprovado. Faz o que a E1.3027 e o ajuste da E1.3040 pedem: o PreToolUse ganha um grupo só do `SubagentHandback`, na forma dos vizinhos (`python3 -s -E`, `${CLAUDE_PLUGIN_ROOT}`, timeout 10 s, acima do `PRAZO_DA_LEITURA_S` de 2 s do hook). Nenhum outro matcher do PreToolUse casa com `SubagentHandback` (lidos todos os matchers do arquivo), então o hook não roda em outra ferramenta e nenhum outro hook passa a rodar na entrega.

Afrouxamento real: não há. Sai a exceção `FORA_DO_HOOKS_JSON` e o `assertEqual` de `test_hooks_json` passa a comparar o conjunto inteiro das fixtures com o registrado (mais estrito); o hook novo só acrescenta uma recusa, com a válvula e a falha aberta que já estavam revisadas no P1c. O `PreToolUse` do `Agent|Task` e os de conformidade seguem iguais.

Teste novo: rodei `python3 -m unittest tests.test_hooks_json_segundo_plano` no head (3 testes, OK) e o mutante sem o grupo do `SubagentHandback` no hooks.json (1 falha, 1 erro: o registro some). Guardas: nenhuma linha de guarda mudou (JSON, mapa de testes, docstring e asserções), então não há mutante a declarar; achados recorrentes AR-1 a AR-16 conferidos, nenhum alcança o diff. Commits em Conventional Commits, em português, um por mudança.

- ci: 055acd420e7a27082e274f41f6cb9da457352936 verde
