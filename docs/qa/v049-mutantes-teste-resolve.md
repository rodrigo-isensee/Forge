---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutantes-teste-resolve
commit: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 mutantes-teste-resolve (PR 1616, lote 2a)

- ci: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a verde via 27cf4f682f07dacf00919cd854f2d2adda30e24e
`gh pr checks 1616` no head: suíte 10/10, mutação das 4 specs do diff, instalação, teto de pulados, catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os 6 testes novos apontados nas specs existem e passam | `python -m unittest` de cada um (CaminhoDoPedido, Fora, Mapa, Vermelho, Automatico, ValidacaoDaSpec) | nome de teste inexistente | passou (6 OK) |
| `forge-mutante --conferir --todas` cai de 10 para 4 linhas "não resolve" | rodado na cópia | spec com teste fantasma | passou: 4 linhas, todas da k164-mesma-base (lote próprio, declarado) |
| Os mutantes das 4 specs mudadas continuam mortos com o teste novo | mutação do CI no mesmo sha (semáforo local recusou: load1/nproc 1.00 > 0.75) | mutante sobrevivente | passou nas 4 specs (impl-forge-check-a, lote-m8-mapa, v049-mescla-automatica-c3, vel-p1p10) |
| Só specs JSON e fragmento mudam; nenhum código de produção | `git diff b9d8ba9a0..HEAD --stat` (5 arquivos: 4 specs, 1 changelog.d) | n/a | passou |

## Cenários e resultado real
- Vermelho antes do verde: não se aplica, não há teste novo nem regra nova; só se troca o nome do teste declarado numa spec (a morte do mutante é a prova, feita pelo CI).
- Afrouxamento real: não há. As specs trocam o teste declarado por um que existe e mata o mesmo mutante, e dois mutantes ganham um teste a mais; nenhuma guarda, invariante nem teste foi removido ou enfraquecido.
- O `--conferir --todas` também lista "id de mutante repetido" entre specs z075-*: pré-existente, fora do diff.
- Carga: load average 3.21 (1 min) no fim da rodada local, curta (conferência e 6 testes unitários).
