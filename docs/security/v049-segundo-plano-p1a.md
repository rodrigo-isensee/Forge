---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1a
commit: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (PR 1402, P1a do AGENTE-PRESO-ESPERANDO-SHELL, E1.1626)

1ª rodada, código 2aae2ae3 (o head 99ee4c72 só acrescenta `docs/reviews/v049-segundo-plano-p1a.md`: `git diff --name-only 2aae2ae3 99ee4c72`). Li o diff inteiro contra a develop (711643cd): `hooks/segundo_plano.py` (119 linhas), as 4 fixtures, a linha do MAPA em `bin/forge-testes:256`, `docs/hooks-fixtures.md`, `tests/test_hook_segundo_plano.py`, as 3 specs de mutante, o fragmento do changelog e `tests/test_hooks.py` (+3/-1). Li também, fora do diff, o que o hook chama: `Hook.campo`, `Hook.projeto`, `Hook.registrar_erro` e `executar` em `hooks/_comum.py`. CI do head 2aae2ae3 (check-runs do commit): suíte 1 a 10, instalação, bateria (passos, verificações longas, python 3.14, pareceres) e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer. Rodei `tests.test_hook_segundo_plano` local: 24 testes, OK.

- ci: 2aae2ae3cbe089d91209b55184d1af59efb4b6ce verde

## Gatilhos
Gatilhos: hook de guarda (lê dado externo do Claude Code e decide a entrega do agente), gravação no erros.log; inerte neste PR (fora do hooks.json)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Cada ataque do brief foi sondado em pasta descartável (HOME e projeto sob tempfile, hook em subprocesso `python3 -s -E`, ambiente sem `FORGE_*`; roteiro em scratchpad do revisor), com o resultado:

**`transcript_path` (A6, `hooks/segundo_plano.py:34-49`).** `..` que resolve dentro da base (`<sub>/../../<sessao>.jsonl`): recusa, como o caminho legítimo (o `realpath` normaliza; sem ganho). `..` que sai da base para um `<sessao>/subagents/agent-<id>.jsonl` limpo fora de `~/.claude/projects`: dúvida `caminho`. Link no `agent-<id>.jsonl` (para um transcript limpo): dúvida `caminho` (linha 47). Link no lugar do `<sessao>.jsonl`, fora da base: dúvida `caminho`. Pasta de outro agente (`agent-<outro>.jsonl` com o `agent_id` do evento): dúvida `caminho` (o nome tem de ser `agent-<aid>`). `agent_id` com `../` e `session_id` de outra sessão: dúvida `caminho` (`fullmatch` na linha 36 e nome da pasta na 42). FIFO no lugar do transcript: dúvida `leitura`, sem travar (`O_NONBLOCK` e `S_ISREG`, linhas 56-60). Não explorável: o `transcript_path`, o `agent_id` e o `session_id` vêm do Claude Code, não do agente, e trocar o arquivo entre o `realpath` e o `open` pede escrita em `~/.claude/projects`, que o sandbox nega ao agente; o `O_NOFOLLOW` cobre o último componente.

**Tamanho e prazo (A5, linhas 24-25, 61-63, 73).** Transcript de 17 MB com o shell lançado: dúvida `tamanho`, sem ler, em 0,12 s. Transcript de 16,3 MB (logo abaixo do teto) com o lançado no fim: recusa em 0,30 s, bem dentro dos 2 s; o vencimento do prazo está provado pelo teste com relógio que corre. A liberação acima do teto é a falha aberta escolhida no desenho (D2): só o próprio agente infla o próprio transcript, e o hook é guarda de processo (R-TETO), não fronteira contra o agente.

**`backgroundTaskId` forjado em texto (AR-15, linhas 79-87).** Um transcript com o id em `message.content` de linha `user`, num `stdout` que imita uma linha JSONL inteira (com `\n` dentro da string), em linha `assistant` com `toolUseResult`, em linha `user` com `isSidechain: false` e com `isSidechain: "true"` (texto): libera sem recusa e sem dúvida. O JSONL escapa a quebra de linha dentro de string, então a saída de um comando não cria linha nova; só o campo do Claude Code conta (lista positiva, sem AR-3).

**JSON malformado (linhas 75-78).** Linhas `{nao json`, bytes `\xff\xfe`, 200 000 `[` aninhados (RecursionError), número de 5 000 dígitos e `null`, seguidas do lançado: recusa. Linha ruim é pulada e não apaga o lançado que vem depois.

**Dúvida forjada para burlar a recusa.** Um `backgroundTaskId` fora de `b[0-9a-z]{8}` no campo do Claude Code, depois de um lançado válido: dúvida `forma` e libera (linha 86). Não explorável: o agente não escreve esse campo (o Claude Code o grava no resultado do Bash), e o mesmo id ruim só em `stdout` não vira dúvida (sonda: recusa). As outras dúvidas que o agente alcançaria são a inflação acima do teto (acima) e nenhuma por `caminho`, que vem do evento.

**Gravação do erros.log por link em `.forge/run`.** Com `.forge/run/erros.log` apontando para um arquivo fora da pasta, a linha da dúvida foi gravada no alvo. O comportamento é do `Hook.registrar_erro` comum (`hooks/_comum.py:2814`, `open(log, "a")`), anterior a este PR e igual em todos os hooks; o texto gravado é de conjunto fechado (`segundo_plano: duvida <motivo>`), e plantar o link pede escrita no `.forge/run` do próprio usuário. Não explorável por este PR; registrado em `docs/kanban/ideias.md` (ERROS-LOG-SEGUE-LINK) pelo quadro congelado.

**`erro-interno` sem traceback (linhas 109-110).** Com `os.open` trocado por um que levanta `RuntimeError('SEGREDO /x/caminho token=abc')`, o hook sai 0, stderr vazio, e o erros.log recebe só `segundo_plano: duvida interno RuntimeError`: nem a mensagem nem o traceback vazam.

**Registro no hooks.json.** `git grep segundo_plano 2aae2ae3 -- '*.json' ':!tests/**'` não acha nada: nenhum `hooks.json`, manifesto ou modelo de projeto registra o hook. `tests/test_hooks.py` (constante `FORA_DO_HOOKS_JSON`) tira o hook só da igualdade entre fixtures e registro e acrescenta a asserção inversa, que falha quando o hook for registrado sem sair da constante: não afrouxa a conferência dos outros hooks e pode ficar.

**PA-7.** AR-3 (lista negativa): o hook usa lista positiva de campos. AR-4 (ambiente do CI): o teste tira `FORGE_*` e troca o HOME. AR-5: o hook roda como os demais (`-s -E`) e ainda não está registrado. Fixtures sintéticas, sem transcript real nem dado pessoal (o repositório é público).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A falha aberta na dúvida é decisão do desenho (D2), já atacada nas rodadas 320, 322 e 323. Ferramentas: leitura do diff e do código chamado, sondas em pastas descartáveis, `git grep` e o teste novo. Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna); o delta não traz segredo, dependência nem workflow. Observação para o P1d em `docs/kanban/ideias.md` (SEGUNDO-PLANO-CONFIG-DIR): a base fixa em `~/.claude/projects` (linha 38) torna o hook inerte com outra pasta de configuração do Claude Code.
