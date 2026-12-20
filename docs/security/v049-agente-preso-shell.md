---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-shell
commit: 657f0f7dfdfa353c26f1c57b888a65806570aa2b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (PR 1601, P1c do AGENTE-PRESO-ESPERANDO-SHELL, E1.2979)

1ª rodada, código 657f0f7d. Li o diff inteiro contra a develop (9808fb46): `hooks/segundo_plano.py` (+38 −7), a classe `Valvula` do teste, as duas specs de mutante e o fragmento, e o desenho curto no corpo do PR. Foco do brief: a contagem de recusas não pode ser forjada pelo agente, e nenhuma recusa legítima deixa de valer fora da válvula. CI do head: todos os checks verdes, mutação das duas specs inclusa. `tests.test_hook_segundo_plano` nesta cópia: 36 testes, OK.

- ci: 657f0f7dfdfa353c26f1c57b888a65806570aa2b verde

Afrouxamento real: sim. A válvula deixa passar a 4.ª entrega com shell vivo, marcada no erros.log (`hooks/segundo_plano.py:160-162`); inerte neste PR (fora do hooks.json até o P1d). O rótulo `afrouxa-regra` é do dono (R-CONFORMIDADE).

## Gatilhos
Gatilhos: hook de guarda (controle protegido em hooks/, lê dado externo do Claude Code e decide a entrega do agente); afrouxa a recusa R-TETO pela válvula

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Sondas em pasta descartável sobre o harness do próprio teste (HOME e projeto sob tempfile, hook em subprocesso `-s -E`; roteiro no scratchpad do revisor), shell vivo em todas:

- **Forja da contagem** (`hooks/segundo_plano.py:96-108`, `:123-126`). Recusam (saída 2, sem marca): três `tool_result` com `is_error` e o id de uma entrega aninhados no conteúdo do resultado do Bash (S1); três `tool_use` `SubagentHandback` dentro do `input` do Bash e resultados com erro para esses ids (S2); as linhas JSON de três recusas como texto na fala do agente e em linha `user` (S3: o texto vai escapado no JSONL e o `split` por linha não abre linha nova); resultados antes da chamada (S4); recusas fora de sidechain (S8). Só blocos de primeiro nível do `message.content` contam, ligados por id a um `tool_use` que o Claude Code gravou, com id que o agente não escolhe. O agente não escreve no próprio transcript (o sandbox nega `~/.claude/projects`, pareceres do P1a e do P1b).
- **Por que a forja não muda o risco.** Para abrir a válvula, o agente só precisa chamar a entrega 4 vezes; forjar recusas não lhe daria nada além disso, e toda abertura grava `segundo_plano: valvula <n> <ids>`. Forjar menos recusas só prenderia mais (falha fechada). O teto é o da própria válvula, aceito no desenho (A13) e medido pelo critério de reversão do PR.
- **Nenhuma recusa legítima some fora da válvula.** A válvula só age com `vivos` e `recusas >= VALVULA` (`:160`) e só sai deste hook; os demais caminhos (`Duvida`, `interno`, recusa R-TETO) ficam como na develop. Hoje nenhum outro hook do `hooks/hooks.json` age no PreToolUse do `SubagentHandback`; se um vier, ele roda em processo próprio e o retorno 0 deste não o anula. Caso legítimo: 3 recusas, entrega aceita e mais 3 abre só depois das 3 novas (S9; `test_rodada_zera_na_entrega_aceita` cobre o lado que recusa).

Observações (sem achado, por proporcionalidade; nenhuma dá ao agente mais que as 4 chamadas):
- Recusas da rodada anteriores ao lançamento do shell contam (S6: 3 recusas, depois o shell, e a 1.ª entrega com ele já passa, marcada). É a rodada do desenho (A14: só a entrega aceita zera).
- O mesmo `tool_result` repetido conta várias vezes (S5); só o Claude Code grava essa linha.
- `tool_use_id` que não é texto vira `TypeError` em `:103` e cai na dúvida `interno`, que libera (S7). É a falha aberta do D2, marcada, sobre forma que o agente não escreve.

## Riscos aceitos e ferramentas
Nenhum risco aceito além do desenho (A13: a válvula, declarada como afrouxamento no PR). Ferramentas: leitura do diff e do código chamado, sondas em pasta descartável, o teste do hook. Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna); o delta não traz segredo, dependência nem workflow.
