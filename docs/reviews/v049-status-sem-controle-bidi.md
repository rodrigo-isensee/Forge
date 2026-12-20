---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-status-sem-controle-bidi
commit: 3e9180cfe706874626be96b93be31d39cde74f58
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1627, Lote 26 STATUS-SEM-CONTROLE-BIDI, R1081-RTL-NO-STATUS, E1.3126 e E1.3138), 1.ª rodada

Diff lido de 034ce1de (Base-sha) a 3e9180cf: `bin/forge-status` (+2 -1), `tests/test_forge_status.py` (+9), `tests/mutantes/v0441-review-3.json` (o mutante da faixa C1, +2 -2) e `changelog.d/v049-status-sem-controle-bidi.md` (+2). Dois commits: o conserto e o ajuste do mutante da faixa C1 em `tests/mutantes/v0441-review-3.json`.

## Parecer
Aprovado.

1. **Cartão:** `sem_controle` (`bin/forge-status:52`) troca por espaço U+200B a U+200F, U+202A a U+202E e U+2066 a U+2069, além de C0, DEL e C1, exatamente as faixas do cartão (`docs/kanban/proximos-2986.md`, Lote 26). Nem mais, nem menos; só muda o que o comando imprime, nenhum controle de fluxo.
2. **Teste:** `test_marca_bidirecional_vira_espaco` (`tests/test_forge_status.py:54`) põe as 17 marcas numa linha do Histórico e confere a igualdade exata da saída e a medida do cartão (0 marcas impressas). Com `bin/forge-status` da base, o teste falha (vermelho antes); os testes de C0 e C1 seguem iguais.
3. **Mutantes:** apliquei à mão, numa cópia fora do clone, 4 mutantes no trecho novo (tirar as 3 faixas juntas e cada faixa sozinha): os 4 morrem no teste novo, e a árvore sem mutante fica verde. O de/para do mutante da faixa C1 (`bin/forge-status:54`, `tests/mutantes/v0441-review-3.json`) casa uma vez na fonte nova e o mutante morre em `test_controle_c1_vira_espaco` (rodado à mão); o job `mutação (specs do diff)` passou no head. A linha mudada é uma expressão regular, não uma guarda de `if` ou `return` de erro: sem mutante novo declarado, como o cartão previa.
4. **Tamanho (H1):** 2 linhas de código, um comportamento só.
5. **Commits:** Conventional Commits em português, um por mudança coerente; fragmento de changelog presente, sem editar o `CHANGELOG.md`.
6. **Afrouxamento real: não.** O mutante da faixa C1 continua mutando só o fim da faixa C1 (`\x7f-\x9f` para `\x7f`), com o mesmo teste; o de/para só acompanha o texto novo da classe. Nenhuma regra, guarda ou invariante fica mais frouxa.

Testes afetados rodados no clone de revisão: `tests.test_forge_status`, OK.

- ci: 3e9180cfe706874626be96b93be31d39cde74f58 verde
Fora `bateria (pareceres)`, `bateria` e `catraca` (PARECER-LE-O-CI): suíte 10/10, instalação, mutação (lista e specs do diff), teto de pulados e árvore provada verdes no head.
