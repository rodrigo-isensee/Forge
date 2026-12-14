---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-parecer-linha-ci
commit: 1f96525e683c5cd5124946bd91f31551a832f7aa
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1467, E1.2062)

1.ª rodada, tudo listado. Diff lido desde a base 1445504e até o 1f96525e: os dois modelos de parecer (review e QA) com a linha de prova do CI, o fragmento do changelog, a classe `ModelosLinhaDoCI` em tests/test_modelos_parecer_avisos_2.py e a spec de mutantes tests/mutantes/v049-modelo-parecer-linha-ci.json. Do 1f96525e ao head 475d24fd entram só os pareceres de review e de QA (`git diff --stat`).

## Gatilhos
Gatilhos: nenhum da lista da R-SEGURANCA (os caminhos tocados não estão em `PROTEGIDOS` de tests/catraca.py); revisado a pedido porque o texto ensina a prova do CI dos portões (PARECER-LE-O-CI) a todos os projetos.

## Achados
- A1 (recomendado) templates/projeto/docs/reviews/_modelo.md:34 · não explorável: o merge exige todos os checks do head (bin/forge-check:1766). "o comentário na linha de baixo" não diz que ele não ressalva o `verde`: a ressalva que a regex recusa na linha passa na de baixo (S1). Dizer "o comentário, sem ressalva ao verde,"; idem qa/_modelo.md:27.

## Sondas

## Detalhe dos achados
Prova do CI não enfraquecida. `PROVA_DO_CI` (bin/forge-check:2569) não muda neste PR. O marcador `<sha40>` (reviews/_modelo.md:36, qa/_modelo.md:29) não casa a regex: um modelo copiado sem preencher falha fechado. Preenchida com 40 hex, a linha casa; com texto depois de `verde`, não. `leu_o_ci` (bin/forge-check:2577) segue presa ao `commit:` do parecer, e a forma `via` segue presa a `so_pareceres_ate`. "fora dele, opcional" bate com `suite_do_parecer`, que retorna vazio fora do Forge (`e_o_forge`): o texto não promete a projeto um portão que não existe, e no Forge não afrouxa nada.

Sonda S1 (em memória, sem tocar a árvore; não prova bloqueante, por isso fora do bloco `## Sondas`): `- ci: <40 hex> verde` seguida de uma linha `vermelho em x` casa `PROVA_DO_CI` (True); `- ci: <40 hex> verde (fora bateria)` não casa (False); `- ci: <sha40> verde` não casa (False).

A1 · evidência: templates/projeto/docs/reviews/_modelo.md:34 e templates/projeto/docs/qa/_modelo.md:27 · caminho de ataque: o portão, com um check vermelho no sha revisado, grava `verde` na linha e a ressalva na de baixo, que o modelo agora convida a usar; o `forge-check pr` aceita a linha. Não leva a merge sem CI verde: `checks_do_head` (bin/forge-check:1766) recusa check pendente, vermelho ou ausente no head do PR, e o `forge-fechar` repete a conferência nos passos 4 e 6. O que se perde é a honestidade do registro, não o portão do merge · severidade: baixa · correção mínima: nos dois modelos, trocar "o comentário na linha de baixo" por "o comentário, sem ressalva ao `verde`, na linha de baixo" (o teste `ModelosLinhaDoCI` procura a frase literal e precisa acompanhar) · esforço: P · dono: o autor do PR (E1.2053).

R-NEUTRO: o texto novo cita o Forge, um ID de regra da fábrica e o `forge-check`, como o modelo já faz; nenhum termo de projeto. `tests.test_forge.Neutralidade` OK.

Testes: `python3 -m unittest tests.test_modelos_parecer_avisos_2`, 6 testes OK no head local (que só soma pareceres ao 1f96525e). A spec de mutantes só cobre o modelo de review; o laço do teste cobre os dois (assunto do QA, sem efeito de segurança).

CI no 1f96525e: check-runs do commit lidos pela API do gh, 21 `success` e 5 `skipped`, nenhum vermelho nem pendente.

- ci: 1f96525e683c5cd5124946bd91f31551a832f7aa verde

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática, `gh` (checks), sonda da regex em Python isolado e a suíte afetada; varredura de segredos e de workflows não se aplica (o diff não toca `.github/` nem configuração).
