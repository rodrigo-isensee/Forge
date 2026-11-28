---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v0481-ambiente-claude-path
commit: 310fdb29b6f82d875c5a04d10384716fd6350c2c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: ambiente (DEVCONTAINER-CLAUDE-NO-PATH, E13.5, classe C), delta 75f2e456..310fdb29 (E14.19)

Delta de teste, sem código de produção: M7, M12 e M16 de tests/mutantes/v0480-ambiente-recriacao.json realinhados à linha nova de scripts/preparar-estacao.sh, e a contagem de README.md em tests/test_reval_delta.py:147 de 1 para 2. Os dois defeitos do review (A1, A2) estão resolvidos.

- ci: 310fdb29b6f82d875c5a04d10384716fd6350c2c verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do review: M7, M12, M16 com o `de` na fonte | `bin/forge-mutante tests/mutantes/v0480-ambiente-recriacao.json` e `tests.test_forge_mutante.ConferirTodas` | `de` igual ao texto atual das linhas 194 e 198 | passou (16 de 16 morreram; ConferirTodas OK) |
| A2 do review: README.md citado em 2 linhas | `tests.test_reval_delta` | contagem exata da lista | passou (15 testes com ConferirTodas, OK) |

## Cenários e resultado real
- Mutantes: M7 `morreu` (preparar-estacao.sh:198), M12 `morreu` (:198), M16 `morreu` (:194); M1 a M16 todos `morreu`, nenhum sobrevivente. Os `para` não mudaram, só o `de`.
- Local: `python3 -m unittest tests.test_reval_delta tests.test_forge_mutante.ConferirTodas` · 15 testes, OK.
- Vermelho: sem teste novo no delta (só realinhamento de spec e de contagem); o vermelho dos dois já está nas sondas do review (S1, S2), e M7, M12, M16 morrem de verdade.

## CI
- `gh pr checks` do head 310fdb29: 14 pass, 5 skipping (jobs de push na develop), 2 fail: `bateria` e `bateria (pareceres)`, que esperam os pareceres. Suíte 1/5 a 5/5, teto de pulados, verificações longas, passos, instalação e catraca verdes.
