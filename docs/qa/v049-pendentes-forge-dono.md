---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-forge-dono
commit: d6dbf6c0d5f609a8be7ee6a150dd024b91ad92d3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 pendentes do forge_dono (PR 1333, E1.1030)

- ci: d6dbf6c0d5f609a8be7ee6a150dd024b91ad92d3 verde

Lido em `gh pr checks 1333`: tudo pass, fora `bateria (espera parecer)`, que espera este parecer.

Diff do head contra a base (d5f4827e): changelog.d, tests/fixtures/mutantes-pendentes.txt (26 para 23, as 3 linhas removidas são M12, M14 e M22), duas specs em tests/mutantes/. `bin/forge_dono.py` não muda; classe T, sem guarda nova, sem linha de guarda mudada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1028: M12, M14 e M22 com trecho `de` único em bin/forge_dono.py | `tests.test_forge_mutante.ConferirTodas` (10 testes, inclui a conferência de toda spec contra a fonte fora as pendentes) | âncora que aparece 0 ou 2+ vezes na fonte | passou (10 OK) |
| Contagem do `de` na fonte igual a 1 nos três | script local sobre as specs | unicidade | M12=1, M14=1, M22=1 |
| Os três mutantes morrem | `forge-mutante` das duas specs, uma por vez | mutante sobrevivente | M12 morreu (forge_dono.py:347), M14 morreu (:352), M22 morreu (:112); as demais linhas das duas specs também morreram |

## Cenários e resultado real
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_mutante.ConferirTodas`: Ran 10 tests, OK.
- `bin/forge-mutante tests/mutantes/v0441-o4-resposta.json`: M1 a M16 todos `morreu` (M12 e M14 incluídos). A primeira tentativa foi recusada por carga acima do teto; repetida com a máquina livre, sem contorno.
- `bin/forge-mutante tests/mutantes/v0441-review-3.json`: M17 a M32 todos `morreu` (M22 incluído).
- Vermelho antes do verde: não se aplica, não há teste novo nem comportamento novo; a prova é a spec que passou a conferir com a fonte e os mutantes que morrem.
- Suíte inteira: só no CI do PR (checks do mesmo sha verdes).
