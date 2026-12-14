---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-parecer-linha-ci
commit: 1f96525e683c5cd5124946bd91f31551a832f7aa
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

E1.2060, review do PR 1467 no head 1f96525e (1.ª rodada, tudo listado). Diff desde a base 1445504e: os dois modelos de parecer (review e QA), o fragmento do changelog, a classe `ModelosLinhaDoCI` e o mutante LC1.

## Achados
- A1 (recomendado) templates/projeto/docs/reviews/_modelo.md:34 · "sem nada depois de `verde` (o `forge-check pr` a recusa)" omite a forma `verde via <sha40>` (G3.7, `PROVA_DO_CI_VIA`), que o `pr` aceita e o `parecer novo` ensina; vale também em templates/projeto/docs/qa/_modelo.md:27. Citar a forma via ou dizer "salvo `via`".
- A2 (recomendado) templates/projeto/docs/reviews/_modelo.md:34 · "no Forge" não diz que a linha é cobrada só do parecer aprovado de review e de QA (`suite_do_parecer`); o reprovado não precisa dela. O mesmo em templates/projeto/docs/qa/_modelo.md:27.

## Sondas

## Parecer
Aprovado. O item faz o que o E1.2053 pede, sem excesso: a linha `- ci: <sha40> verde` aparece uma vez em cada modelo, sozinha, e a frase do comentário na linha de baixo vem antes dela.

- Regex: preenchida com um sha de 40 caracteres, a linha casa `PROVA_DO_CI` (bin/forge-check:2569) nos dois modelos; com texto depois de `verde`, não casa; o marcador `<sha40>` sem preencher também não casa, então um modelo copiado sem trocar não passa como prova (sonda em memória, sem tocar a árvore).
- Quando é exigida: "no Forge, PARECER-LE-O-CI; fora dele, opcional" bate com `suite_do_parecer` ("Fora do Forge, nada") e com `e_o_forge` (manifesto `forge` e sem `.forge/versao`). Ressalvas de precisão em A1 e A2, sem defeito que bloqueie.
- R-NEUTRO: o texto cita o Forge e um ID de regra da fábrica, como as linhas que já existem no modelo (linha 13); nenhum termo de projeto. `tests.test_forge.Neutralidade`: 3 testes OK.
- Testes: `tests.test_modelos_parecer_avisos_2` com 6 testes OK; a classe afirma o mínimo de 2 modelos (item 11 do checklist) e conta exatamente 1 linha por modelo.
- Mutante LC1: o `de` é único no modelo de review; aplicado em memória, a contagem cai de 1 para 0 e o teste falha (morto). O `bin/forge-mutante` não rodou: a fila R-TETO estava ocupada por tarefa pesada de outra sessão. Não é guarda de código (é texto de modelo), e o laço do teste cobre também o modelo de QA.
- Commit único, Conventional Commits em português, fragmento em `changelog.d/`; tamanho bem abaixo do teto H1 (só documentação e teste).
- CI: `gh pr checks 1467` no 1f96525e, todos concluídos e verdes; só `bateria (espera parecer)` pendente, fora da linha.

- ci: 1f96525e683c5cd5124946bd91f31551a832f7aa verde
