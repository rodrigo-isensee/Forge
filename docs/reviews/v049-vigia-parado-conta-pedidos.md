---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: b5224c3129ed949f8779b51f91f2434582ddff95
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1607, cartão PARADO-CONTA-PEDIDOS-ABERTOS, E1.3002), volta 1

Revalidação pelo delta (`forge-check parecer delta`, lido: `revalida: sim`, `docs/adr/0003-hooks-deterministicos-e-silenciosos.md` mudou depois do parecer em 81760dae). Delta lido de 81760dae a b5224c31: ADR 0003 item 7 (1 linha), `tests/test_vigia_parado.py` (+6 -1), `tests/mutantes/v049-vigia-parado-conta-pedidos.json` (+20) e os pareceres dos outros portões. `hooks/vigia.py` não mudou: o código revisado na 1.ª rodada vale.

## Achados

## Sondas

## Parecer
Aprovado.

1. **A1 da 1.ª rodada, resolvido:** o item 7 da ADR 0003 diz agora que, dentro do mesmo PR composto, o empate fica com o primeiro na ordem do composto (review, QA, segurança). Confere com o código (`hooks/vigia.py:793`, ordem do `split("/")`) e com `PAPEIS` (`hooks/vigia.py:700`), cujos compostos estão todos nessa ordem.
2. **Testes novos:** o empate com entrada assimétrica e espelhada (`test_empate_fica_com_o_papel_do_pr_de_menor_numero`) prova a regra do menor número nos dois sentidos; o empate no composto (`test_empate_no_mesmo_pr_composto_segue_a_ordem_do_composto`) prova a frase nova da ADR. Igualdade exata, sem afrouxar asserção.
3. **Mutantes:** `tests/mutantes/v049-vigia-parado-conta-pedidos.json` declara agora a guarda `n < 2` (`hooks/vigia.py:796`), a ordem da contagem (`hooks/vigia.py:792`, desempate pelo menor número) e a divisão do composto (`hooks/vigia.py:793`). O `forge-mutante` local recusou pela carga da máquina (load1/nproc 1.00, teto 0.75); apliquei os 3 à mão, numa cópia fora do clone, com a classe `Gargalo`: os 3 morrem, e a árvore sem mutante fica verde. O job do CI `mutação (specs do diff)` passou no head.
4. **Afrouxa-regra:** segue **não real**, como na 1.ª rodada: a frase nova só fixa o desempate dentro do composto; o gatilho do `block`, o teto de 280 caracteres e a lista positiva não mudam. A marca do título é a de procedimento, pelo texto do item 7 mudado; o rótulo segue com o dono (`R-DECISAO`).
5. **Catraca:** o corpo do PR traz agora `## Projeto de origem` e `## Como medir`; a `catraca (conferência)` passou no head. A pendência 8 da 1.ª rodada fecha.

Testes afetados rodados no clone de revisão: `tests.test_vigia_parado`, `tests.test_hook_vigia` e `tests.test_hook_vigia_f4`, 89 testes, OK.

- ci: b5224c3129ed949f8779b51f91f2434582ddff95 verde
Fora `bateria (pareceres)`, `bateria` e `catraca` (PARECER-LE-O-CI): suíte 10/10, instalação, mutação e árvore provada verdes no head.
