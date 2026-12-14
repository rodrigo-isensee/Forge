---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-declarado-selado
commit: b62db5365e795f9f2b841cd50e37e3c9ee4ca167
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1771, PR 1430, PR-1 do ENTREGA-SEM-DECLARADO-VIRA-CONFIRA, X1 e X5), revalidação

Instância diferente do autor (E1.1742). Revalidação (H3, `R-REVIEW`) do parecer reprovado em `19851bda` (commit 4df7060d), só o delta. `gh pr view 1430 --json headRefOid` = `b62db536`, sem commit depois dele.

## Delta
- delta lido: `forge-check parecer delta` em `19851bda..b62db536`, sem o que veio da develop: `bin/forge-check` (`declarado_da_forma_antiga`, `base_do_brief` nova, `declarado_da_entrega` e `escopo_das_voltas` com `mesma_base`), `bin/forge-testes`, `tests/test_entrega_declarado_selado.py` (3 testes novos e o parâmetro `base` do fixture), `tests/mutantes/v049-entrega-declarado-1.json` (ED3, ED4 seguem o trecho novo), `tests/mutantes/v049-entrega-declarado-1-2.json` (ED8 a ED11) e `tests/mutantes/v0457-escopo-ponto.json` (M3 sem o `]`).
- A1 fechado (f28b80e5): a forma antiga passa `mesma_base=(base, base_sha)` e `escopo_das_voltas` descarta o anterior com outra Base ou Base-sha; a forma `--pedido` não passa o filtro (`mesma_base=None`), e a saída dela não muda (requisito (d)). O teste `test_x5_anterior_com_outro_base_sha_nao_entra_na_uniao` é a sonda S1 da 1.ª rodada: agora rc 1 com o arquivo fora.
- A2 fechado: a metade `Base:` tem teste no brief achado e na união (`Base: homolog`, mesmo Base-sha), com ED8 e ED11.
- Merge ed55e2d7: o conflito em `bin/forge-testes` mantém os dois módulos (`test_entrega_declarado_selado` e `test_publicar_sonda_s1`, que veio da develop); sem outra mudança no domínio.
- b62db536: o trecho `de`/`para` do M3 segue a linha quebrada pela volta; `--conferir` acha cada trecho no lugar.

## Verificação
- ci: b62db5365e795f9f2b841cd50e37e3c9ee4ca167 verde
- `gh pr checks 1430`: run 49084058327 no head `b62db536` (`completed success`): suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada e catraca (conferência) `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, por desenho.
- Testes afetados: `python3 -m unittest tests.test_entrega_declarado_selado tests.test_publicar_sonda_s1 tests.test_selo_e_entrega.VoltaNaMesmaBranch`: `Ran 21 tests ... OK`.
- Mutantes: `bin/forge-mutante --cobertura --base 4df7060d`: `bin/forge-check:4203` coberta por ED4/ED8 e `:12188` por M3/M4/ED9/ED11; `--conferir --base origin/develop`: trechos no lugar. Rodada com `--processos 1`: ED1 a ED11 (12 de 12) e M3, M4 `morreu`.

## Parecer
Aprovado. O delta fecha o A1 (X5 também nos anteriores unidos, só na forma antiga) e o A2 (a metade `Base:` da guarda), cada guarda nova com teste do ramo de falha e mutante morto; o merge da develop resolve o conflito sem perder módulo, e a âncora do M3 está no lugar. CI do head verde.
