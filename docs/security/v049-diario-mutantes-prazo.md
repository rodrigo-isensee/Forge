---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-prazo
commit: e9b5a1ad156611a3652d46df813a518d06ee8757
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1498, prazo por spec no job de mutantes do diário, E1.2252)

1ª rodada, head e9b5a1ad, um commit sobre a base 11dd1710 (merge-base igual à base do brief). Diff inteiro lido: o passo do job `mutantes` em `.github/workflows/diario.yml:140-153`, o teste novo `tests/test_diario_mutantes_prazo.py`, a spec `tests/mutantes/v049-diario-mutantes-prazo.json` e o fragmento do changelog. CI do head (run 49431671694, headSha e9b5a1ad): suíte 1 a 10, instalação, bateria (passos, verificações longas, pareceres), catraca (conferência), teto de pulados e mutação das specs do diff verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo do dono.

- ci: e9b5a1ad156611a3652d46df813a518d06ee8757 verde

## Gatilhos
Gatilhos: workflow do CI (job do diário que vigia os mutantes na develop e alimenta o cartão de quebra)

## Achados

## Sondas

## Detalhe dos achados
**O prazo não esconde mutante vivo.** Toda saída diferente de 0 marca `ruim=1` (`.github/workflows/diario.yml:150-151`): o rc 124 do prazo com a mensagem `mutante sem fim`, qualquer outro (mutante vivo, spec inválida, 125/126/127 do próprio `timeout`) com `mutante vivo ou inválido`. O `timeout` não converte saída não nula em 0, e o `|| rc=$?` (`:148`) leva a saída ao `rc` sem abortar o `bash -e` do passo. Uma spec com mutante vivo e lenta sai como `sem fim` em vez de `vivo`: o veredito dela fica desconhecido, mas o job sai 1 (`:153`), `needs.mutantes.result` fica diferente de `success` e o job `cartao` abre ou comenta a issue (`:158`). A perda é só do rótulo da causa, não do alarme. Sonda local: `timeout 1` sobre um processo que trata o SIGTERM e sai 143 devolve 124, então o rc do prazo é estável mesmo com o tratador de sinal do `bin/forge-mutante`.

**Falha fechada.** Sem o `timeout` no runner, o passo sai 1 antes do laço (`:142`), e nenhuma spec roda sem prazo; o teste `test_sem_timeout_no_runner_falha_fechado` prova que nada é chamado e o resumo fica vazio. Se o `bin/forge-mutante` travar no SIGTERM, o `timeout` sem `-k` espera até o `timeout-minutes: 60` do job, que sai `cancelled`; isso também é diferente de `success` e abre o cartão, então não abre caminho para o verde. O SIGTERM não deixa a árvore suja para a spec seguinte: os mutantes rodam em cópias de `mkdtemp`, o tratador do sinal mata os grupos de processos (`bin/forge-mutante:318`, `:338`) e o `finally` apaga as cópias (`bin/forge-mutante:1686-1689`).

**Injeção e segredo.** A linha da fatia vem de nomes de arquivo de `tests/mutantes/` no checkout da `develop` (gerada em `:114-139`), não de entrada de terceiro; o teste `test_ids_seguem_como_argumento_e_nome_malicioso_nao_executa` mostra que `;` e `$(...)` na linha viram argumento, sem execução. A linha nova do resumo (`:149`) escreve o caminho da spec no resumo do passo, sem segredo. Nenhum segredo, `env`, `permissions`, ação ou gatilho novo entra: o fluxo segue com `contents: read` no topo (`:13-14`), `persist-credentials: false` no checkout (`:101`) e o `GH_TOKEN` só no job `cartao`, que o PR não toca.

**Teste rodado.** `tests.test_diario_mutantes_prazo` local no head: 7 testes, OK (o laço é extraído do yml e executado de verdade, com o prazo reduzido só no texto extraído).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código no head, o teste novo, uma sonda do código de saída do prazo e o CI do head; sem suíte local (brief). Faltam no PATH o linter de workflows, o auditor de workflows e o varredor de segredos (lacuna); o delta não traz segredo, dependência nem permissão.
