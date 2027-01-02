---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-testes-saida-3
commit: f5495c08fc7bb5dfe71aebe25b559df8514ede16
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (PR 2092, E900.1749)

Escopo: `bin/forge_pronto.py` (`VIOLACAO` e `conferir`), `tests/test_forge_pronto.py` (2 testes novos), a spec nova `tests/mutantes/v052-pronto-testes-saida-3.json`, o M8 de `tests/mutantes/v049-pronto-espera-rotulo.json` e o fragmento em `changelog.d/`. Um comportamento só, 8 linhas mexidas no código, dentro do H1.

## Achados
- A1 (recomendado) bin/forge_pronto.py:30 · nenhum teste prova o `re.M`: a violação do teste da espera está na 1.ª linha, e na saída real vem depois de outras. Sem o `re.M`, os 15 testes de `Agregador` passam e a espera real vira reprovada. Somar um teste com linhas antes da violação e o mutante.
- A2 (recomendado) bin/forge_pronto.py:98 · o critério copia a `VIOLACAO` do `bin/forge-testes` em vez de ler a linha final `forge-testes: espera:`, que só o `desfecho` imprime. Trocar num item próprio fecha o limite escrito no PR e tira o padrão repetido.

## Sondas
- S1 · passo `testes` sai 3 com `R-CONFORMIDADE: bin/x` numa linha · espera: rc 3, espera do rótulo · obtido: rc 3, espera do rótulo
- S2 · passo `testes` sai 3 com `FAILED`, sem saída, ou com a violação recuada · espera: rc 1, `reprovado (saída 3)` · obtido: rc 1, `reprovado (saída 3)` nos três
- S3 · passo `testes` sai 0, 1 ou 2 com violação na saída · espera: rc 0, 1 e 2, como antes · obtido: rc 0, 1 e 2
- S4 · outro passo sai 3 com violação na saída · espera: rc 1 · obtido: rc 1
- S5 · espera do rótulo junto de um passo que sai 2, e de um que sai 1 · espera: rc 2 e rc 1 · obtido: rc 2 e rc 1
- S6 · passo `testes` sai 3 por conta própria e imprime linha com forma de regra (limite do PR) · espera: nunca 0 · obtido: rc 3, espera, `não é verde`
- S7 · `VIOLACAO` sem o `re.M`, com a violação na 3.ª linha · espera: algum teste de `Agregador` falha · obtido: rc 1 no lugar de 3 e os 15 testes passam (A1)

## Parecer
Aprovado, sem bloqueante.

**Saída 3.** Só é espera quando a saída do passo `testes` traz a linha de violação; sem ela, reprova e mostra o código (S1, S2). Não há espera real que passe a reprovar: o `desfecho` de `bin/forge-testes` dá 3 quando a catraca sai 3 ou quando `so_falta_rotulo` achou violação com o mesmo padrão, e a catraca só sai 3 imprimindo as violações, cada uma numa linha que começa com o ID da regra. O `forge-testes` repassa essa saída inteira ao pronto.

**Saídas 0, 1 e 2 e a ordem.** Iguais (S3, S4, S5): reprovada vence não verificável, que vence a espera.

**Limite escrito no PR.** Aceitável neste item. Antes, toda saída 3 do passo era espera; agora, só a que traz a linha. O caso que sobra é menor que o de antes, sai 3 e diz "não é verde" (S6). O conserto completo é o A2.

**M8 de v049.** Não perde cobertura, e a troca era necessária: com a guarda nova, o teste antigo, de saída 1 e sem texto, passa sob o M8 e não o mataria sozinho; o teste novo, de saída 1 com violação, falha por asserção e o mata. Conferido com a troca aplicada em memória, um teste de cada vez. No CI do head, M1 a M8 dessa spec e o M1 da spec nova deram `morreu`.

**afrouxamento real: não.** A mudança estreita a espera: um caso que saía 3 agora sai 1, e nenhum caso passa a sair 0. A catraca do CI aponta só `bin/forge_pronto.py`, por ser arquivo protegido, e espera o rótulo do dono.

**Checklist (leitura).** Nomes claros, docstring de `conferir` atualizada, testes com `python -I`, commit único em Conventional Commits, fragmento de changelog presente. `tests.test_forge_pronto`: 49 testes OK. `forge-mutante --cobertura --base aafe24463`: linha 98 coberta. O `forge-mutante` local recusou rodar pela carga da máquina; a prova da mutação é a do CI.

- ci: f5495c08fc7bb5dfe71aebe25b559df8514ede16 verde
  (gh pr checks 2092: todos os checks concluídos e verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.)
