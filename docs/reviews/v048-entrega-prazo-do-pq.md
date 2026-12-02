---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prazo-do-pq
commit: 453b5174c6a7c8c6222b06b5f334a957230f6fe9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, PR 1130 (E14.1297)

Primeira rodada do PR 1130 (defeito ENTREGA-PRAZO-10-MIN, etapa E14.1232, DECISÃO DO DONO 29/11 21:29), só o diff contra a `develop` (Base-sha `6cefa9bd8471`): `bin/forge-check` (+8 -3), `tests/test_forge_run.py`, `tests/mutantes/v048-entrega-prazo-do-pq.json` e o fragmento do changelog. São 11 linhas de código, dentro do teto H1, e um comportamento só.

- ci: 453b5174c6a7c8c6222b06b5f334a957230f6fe9 verde

O `gh pr checks 1130` lê hoje o head `18da53976b91` (o parecer de QA, só `docs/qa/`), ainda em curso. No sha revisado, os check-runs do commit estão todos concluídos e verdes (suíte 1/10 a 10/10, instalação, bateria, catraca, árvore já provada). Os pulados são só os jobs de push na `develop`.

## Ferramentas (citadas, sem refazer)
- `bin/forge-mutante --processos 1 tests/mutantes/v048-entrega-prazo-do-pq.json` em 453b5174c6a7: EP-M1, EP-M2 e EP-M3 morreram (`bin/forge-check:11399`), EP-M4 morreu (`:11401`) e EP-M5 morreu (`:11517`).
- `bin/forge-mutante --cobertura --base 6cefa9bd8471...`: a única condição mudada (`bin/forge-check:11399`) está coberta por EP-M1 a EP-M3.
- `python3 -m unittest tests.test_forge_run`: 23 testes, OK. No commit de teste `814e2b395` (antes da correção), `PrazoDoPqComCi` falha em 2 de 4 testes, o do CI verde e o da branch e head lidos. Os 2 de falha fechada já passavam, como deve ser.

## Leitura
- **Falha fechada.** O PQ que passa do prazo só deixa de reprovar quando `prova_do_ci` devolve linhas e nenhuma delas reprova. Ler `prova_do_ci` (`bin/forge-check:11452`) mostra que todo ramo que não é verde reprova: sem rede ou `gh pr view` ilegível, head do PR diferente do entregue, título igual à linha do brief, checks não lidos ou head mudado durante a leitura, check vermelho ou pendente, nenhum check. A lista vazia também reprova (EP-M3) e `linhas_do_ci=None` cai no caminho antigo. Os testes de falha fechada cobrem o CI vermelho ou pendente e o caso sem linhas, e o falso devolve exatamente o par `(linha, True)` que `prova_do_ci` produz.
- **Branch e head certos.** O lambda passa o `branch` e o `head` da conferência (`sha_do_commit` da branch), e `prova_do_ci` confere `headRefOid == head` antes e depois dos checks. O teste afirma a tupla exata `("melhoria/x", head)`, não um prefixo (checklist 12), e o EP-M5 morre por ele.
- **Avaliação preguiçosa.** O `gh` só é chamado quando o tempo estoura. Nos outros PQs não há custo novo de rede.
- **Saída.** A linha `pendente: ... (ENTREGA-PRAZO-10-MIN)` vai com `reprova=False`. Nenhum consumidor em `bin/`, `scripts/` ou `hooks/` interpreta o prefixo `pendente:` como reprovação: o resultado vem só do booleano (`any(r for _, r in linhas)`).
- **Regras e ADRs.** O título do PR traz `[afrouxa-regra: ...]` com a decisão do dono, como pede o destaque de afrouxamento. O fragmento do changelog está em `changelog.d/`.
- **Commit `814e2b395` vermelho de propósito.** Não atrapalha e não precisa ser juntado. O CI e a catraca leem o head. O commit é a prova de "falha antes, passa depois" (reproduzida acima) e vem logo seguido da correção `02705f36`. O único custo é um commit vermelho no histórico da `develop` para quem fizer bisect, menor que perder a prova.

## Parecer
Aprovado. A correção faz o que o defeito pede, nem mais nem menos: com o CI do PR verde no head, o PQ que passa do prazo vira pendente com aviso; vermelho, pendente, sem rede ou sem linhas, continua reprovando. Os mutantes EP-M1 a EP-M5 morrem, e a leitura do CI usa a branch e o head entregues. A chamada de `prova_do_ci` do caminho do Forge (`bin/forge-check:11643`) repete a leitura do CI quando o prazo estoura. É redundância de rede sem efeito no resultado, por isso não vira achado.
