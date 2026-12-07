---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-placar-recusa-folga
commit: 685264f342b16187226d22a5d0713889498a021f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.865), PR 1298, recusa por folga no placar de mutação

## Rodada 1 (E1.865, head 685264f3)
Escopo: diff `399f3d81..685264f3` (o Base-sha do brief é a merge-base com a develop), com 4 commits (`b69a4e43`, `0412db12`, `ea0967f4` e `685264f3`) em 4 arquivos: `scripts/placar-mutacao.py` (+22/-2), o teste `tests/test_placar_recusa_folga.py`, a spec `tests/mutantes/v049-placar-recusa-folga.json` e o fragmento do changelog. Está dentro do teto H1.

- ci: 685264f342b16187226d22a5d0713889498a021f verde
- Runs lidos: 47887369927 e a catraca 47887478439. Só `bateria (espera parecer)` ficou pendente (ADR 0008).
- Teste do item: `python3 -m unittest tests.test_placar_recusa_folga` dá 5 OK no head. Com o `scripts/placar-mutacao.py` da develop, dá `FAILED (failures=2, errors=1)`.
- Mutantes declarados em `tests/mutantes/v049-placar-recusa-folga.json`: os 8 morreram, um por linha de guarda mudada (linhas 93, 95, 96, 97, 121, 124 e 132). A primeira tentativa foi recusada por folga (rc 2, "Nada foi executado"), que é justamente o caso que este item trata.
- Leitura: `causa_da_recusa` exige rc 2 e a frase no stderr, que é o que o `bin/forge-mutante` imprime nas recusas antes de rodar (linhas 1036, 1041, 1287, 1522 e 1526). O `next(...)` não falha, porque a guarda garante que a frase está numa linha. A causa sai numa linha só, sem caractere de controle e cortada em 200 caracteres. A spec recusada fica fora de `falhas=` e das colunas, e a linha final ganha `recusadas=<n> (...)`. Sem recusa, a saída é igual byte a byte, como prova `test_saida_sem_recusa_fica_igual_a_de_antes`. O subprocesso roda com ambiente limpo e com `-I`. Os itens do Entregar batem com os commits.
- Integração: pelo brief, o PR só entra na develop depois da promoção da 0.49.2.

## Parecer
Aprovado no head 685264f3. Faz o que a etapa pede, sem defeito provado e sem achados.
