---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-p1b
commit: 76a95fdce6c4bca94c423cd92e7cbcb099259a00
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (PR 1557, P1b do AGENTE-PRESO-ESPERANDO-SHELL, E1.2498)

1ª rodada, código 76a95fdc (o head dd3b3f4c só acrescenta `docs/reviews/v049-segundo-plano-p1b.md`). Li o diff inteiro contra a develop (32744177): `hooks/segundo_plano.py` (+26 −10), `tests/test_hook_segundo_plano.py` (classe `Terminado`), as duas specs de mutante, o fragmento e o índice. Foco do brief: o subagente forjar o término do próprio shell para escapar do teto (R-TETO). CI do head: todos os checks verdes, mutação dos dois specs inclusa; só `bateria (espera parecer)` pendente, por este parecer. `tests.test_hook_segundo_plano` nesta cópia: 30 testes, OK.

- ci: 76a95fdce6c4bca94c423cd92e7cbcb099259a00 verde

## Gatilhos
Gatilhos: hook de guarda (lê dado externo do Claude Code e decide a entrega do agente); inerte neste PR (fora do hooks.json)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Sondas em pasta descartável, sobre o harness do próprio teste (HOME e projeto sob tempfile, hook em subprocesso com `-s -E`, ambiente sem `FORGE_*`; roteiro no scratchpad do revisor). Shell A (`bq1w2e3r4`) e B (`bz9y8x7w6`) lançados; a forja tenta terminar B:

- **Summary escapado** (`hooks/segundo_plano.py:27-30`): notificação real do fim de A com a descrição do comando trazendo o bloco inteiro de B, escapado como o Claude Code grava: recusa citando só B. **Texto livre**: o bloco no `stdout`/`tool_result` do Bash, na fala do agente e em linha `user` com `content` texto sem `origin`: recusa (A e B).
- **Linha de outro tipo** (linhas 72-82 e 96-99): `type: system` com `origin.kind` de notificação, `attachment` `edited_text_file` com o bloco no trecho, `queued_command` com `commandMode: prompt` (mensagem do pai), `origin.kind: coordinator`, `isSidechain` texto: todos recusam. Status `running` de B, id em maiúsculas ou com espaço: recusa.
- **Outro agente** (linhas 38-53, inalteradas): o fim de B gravado no `agent-<outro>.jsonl` da mesma sessão não libera o agente do evento (recusa): o hook lê só o arquivo do `agent_id` do evento. **Legítimo**: A e B terminados (uma forma cada): libera calado.
- **Campos que o agente alimenta dentro de uma notificação real.** O agente controla texto em três campos do bloco: `<summary>` (descrição do comando), `<event>` (saída do Monitor) e `<result>` (relato de agente em segundo plano). Conferi a forma real nos transcripts locais desta máquina, lidos sem copiar conteúdo: 17 793 blocos de notificação em transcripts de subagente (17 790 de shell), 1 565 `<event>` e 15 497 `<result>` em todos os transcripts; nenhum traz `<` cru dentro desses campos (aparecem `&lt;`, `&gt;`, `&amp;`). Sem `<`, nenhum texto do agente abre `<task-notification>`, e a regex exige o bloco linha a linha.

Observação (sem achado, por proporcionalidade): a garantia depende do escape do Claude Code, não do hook. A regex casa em qualquer posição do texto (`findall`, linha 98); sonda hipotética com o `<summary>` cru (forma que o Claude Code não grava hoje) libera B. Se a forma mudar, o efeito é o de toda falha aberta do D2, numa guarda de processo, não fronteira contra o agente. Escrever a linha direto no próprio transcript continua fora do alcance do agente (o sandbox nega escrita em `~/.claude/projects`, como no parecer do P1a). Para o P1d: um teste de forma real (corpus sintético que imite o escape) já está na fixture `bloco()` do teste; vale mantê-la viva se o Claude Code mudar a notificação.

O A1 do review (linha reconhecida pelo campo sem bloco que case vira `vivo`) é falha fechada: não abre escape, só pode prender; não é de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código chamado, sondas em pasta descartável, varredura estrutural dos transcripts locais (sem copiar conteúdo), o teste do hook. Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna); o delta não traz segredo, dependência nem workflow.
