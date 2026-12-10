---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-placar-recusa-folga
commit: d2b5c0577eb34c95f18a2c2c3553781100bb2b8a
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

## Rodada 2 (E1.895, head d2b5c057)
Revalidação só do delta `685264f3..d2b5c057` (volta 1 do E1.848), lido por `forge-check parecer delta`, que deu `revalida: sim` porque `bin/forge-testes` mudou. São 2 commits de código, `c6faf060` e `d2b5c057`. O resto do delta é parecer de QA e de segurança, fora do domínio deste review.

- Delta lido: `scripts/placar-mutacao.py` (+10/-3), `tests/test_placar_recusa_folga.py` (+29), `tests/mutantes/v049-placar-recusa-folga.json` (os mutantes das guardas das linhas 100 e 101 reescritos para o código novo), `tests/mutantes/v049-placar-recusa-folga-2.json` (2 mutantes novos na guarda da linha 95), `bin/forge-testes` (+1 módulo no mapa de `bin/forge-mutante`) e `tests/test_testes_tocados.py`.
- ci: d2b5c0577eb34c95f18a2c2c3553781100bb2b8a verde
- Runs lidos: o CI 47921292249, com todos os jobs em `success` ou `skipped`, e a catraca 47921292275. O head do PR já está em `85806c3e`, mas o diff dele contra `d2b5c057` mexe só em `docs/qa/` e `docs/security/`.
- Leitura: `linha_de_recusa` só aceita a linha que começa com `forge-mutante: ` e termina em `Nada foi executado.` ou traz `Nada foi executado; tente de novo`. Conferi contra o `bin/forge-mutante`: as recusas das linhas 1036, 1041, 1287, 1511 (que fecha na 1513), 1522 e 1526 casam. As linhas 1320 e 1492 (`nada foi executado`, minúscula) não casam. As linhas `  - <problema>` começam com espaço, e o executor sai em `repr`, sem quebra de linha, de modo que a sonda S1 da segurança deixa de valer como recusa. A guarda do rc continua no mesmo `if`, e o `next(..., None)` tira o `StopIteration` que antes só a ordem das guardas evitava.
- Testes do delta, um por vez com `FORGE_SUITE_PROCS=1`: `tests.test_placar_recusa_folga` deu 7 OK, e `tests.test_testes_tocados` deu 219 OK (1 pulado).
- Mutantes: rodei `bin/forge-mutante --base 685264f3` nas duas specs e os 10 morreram. O mutante que tira o `endswith` da linha 95 morreu por erro do teste declarado, que é um ramo válido do veredito.
- Achados anteriores: a rodada 1 não teve achado. O A1 da segurança (a frase ecoada da spec) está fechado pelo `test_frase_ecoada_da_spec_invalida_continua_falha` e pela `SondaS1`, que roda o `forge-mutante` real.

## Parecer
Aprovado no head d2b5c057. O delta fecha a sonda S1 sem abrir furo novo, e não há achados.
