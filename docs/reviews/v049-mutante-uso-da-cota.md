---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 23684984a9247b38fba238fccde1e341171e4273
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (uso da cota de CPU do cgroup, PR 1436)

Etapa E1.1880, brief v049-tech-lead-1009, head 23684984, base e71f1022. Revalidação só no delta 7e965404..23684984 (a correção E1.1864 do parecer de segurança reprovado); a 1.ª rodada (E1.1861, head 3552beee) aprovou o resto.

- ci: 23684984a9247b38fba238fccde1e341171e4273 verde
- delta lido: `forge-check parecer delta docs/reviews/v049-mutante-uso-da-cota.md` (revalida: sim, `bin/forge_apoio_testes.py` mudou); 3 arquivos, +88 −5: `bin/forge_apoio_testes.py`, `tests/test_mutante_uso_da_cota.py`, `tests/mutantes/v049-mutante-uso-da-cota-4.json`
- depois do head: só 1968a726, parecer de segurança (`docs/security/`), sem código

Contagem por severidade: 0 bloqueantes, 1 recomendado.

## Achados
- A1 (recomendado) bin/forge_apoio_testes.py:44 · razão subnormal positiva (cpu.max "1 1" seguido de 310 zeros, só por FORGE_CGROUP forjado) passa o `razao != 0` e a medida sai `inf`, não None; sem exceção e no sentido conservador (lê como cota cheia). Sugestão: exigir `math.isfinite` no resultado.

## Parecer
Aprovado. O delta faz o que a E1.1864 pede, nem mais nem menos: valores fora da faixa do float dão `None`, nunca exceção.

- **`_cota_em_cpus`:** a divisão `cota / periodo` de inteiros sobe `OverflowError` com a cota enorme; o `except ArithmeticError` a pega (S2). Período enorme arredonda a `0.0` e cai em `None` pelo `razao != 0` (S1), o que evita a divisão por zero depois. Vale para `limites_do_cgroup` e `uso_da_cota_de_cpu`, que usam a mesma função.
- **`uso_da_cota_de_cpu`:** `usage_usec` enorme sobe `OverflowError` na conversão do inteiro para float; o `except OverflowError` estreito devolve `None` (S3). O tipo da exceção é o certo nas duas guardas, sem `except` largo.
- **Testes:** 3 casos novos, um por sonda, e S1 e S2 conferem as duas funções. Rodei o arquivo no head: `Ran 25 tests`, `OK`.
- **Guardas:** 5 linhas de guarda mudadas, 5 mutantes em `tests/mutantes/v049-mutante-uso-da-cota-4.json` (UDC-M23 a M27), cada um com o teste do ramo de falha; o M23 (`ZeroDivisionError` no lugar de `ArithmeticError`) prova que o tipo da exceção importa. A catraca e a `catraca (conferência)` estão verdes no head.
- **A1:** sonda própria: com o cpu.max do achado e `usage_usec` de 0 a 10000000000, `uso_da_cota_de_cpu` devolveu `inf`. Não bloqueia: só um `FORGE_CGROUP` forjado chega lá, não há exceção, e o `inf` leva o chamador do A2 a esperar, não a passar do teto. Vira cartão depois do merge.

Tamanho: 13 linhas de código a mais, dentro do teto H1, um comportamento só. Commit limpo em Conventional Commits em português.
