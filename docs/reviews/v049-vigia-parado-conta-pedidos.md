---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: 81760dae3991ae7bf10d7494458e95503f9b60fd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1607, cartão PARADO-CONTA-PEDIDOS-ABERTOS, E1.3002)

Escopo lido: o commit 81760dae sobre a base 5c7addc93 (8 arquivos, 79+ 8-). Código: `hooks/vigia.py`, 15 linhas a mais e 1 a menos (teto H1 folgado, um comportamento só). Classe C (`forge-check classe`, citado do log da catraca: sensível `hooks/vigia.py`).

## Achados
- A1 (recomendado) docs/adr/0003-hooks-deterministicos-e-silenciosos.md:74 · o empate dentro do mesmo PR composto (review/QA) cai na ordem do composto (review, QA, segurança), não no número do PR; a emenda só fala do PR de menor número; dizer a ordem numa frase

## Sondas

## Parecer
Aprovado.

1. **Pedido:** a função `gargalo` (`hooks/vigia.py:788`) conta, nos PRs sem agente já filtrados por `prs_parados`, cada papel do composto em separado e devolve `gargalo <papel>: <n> PRs` só com 2 ou mais (`hooks/vigia.py:796`). Conta todos os PRs, não só os 3 mostrados (teste próprio). Faz o que o cartão pede, sem trava nova: a parte entra no `reason` que já existia, antes da parte de preso, e o laço do teto corta a última parte primeiro (preso, depois o gargalo), como a emenda diz.
2. **Empate:** o `max` do Python devolve o primeiro máximo e o dicionário guarda a ordem de inserção, que segue o número do PR; o empate fica com o papel visto primeiro, como a emenda pede. Ressalva no A1, só de texto.
3. **Entrada ao modelo (ADR 0003 item 7, AR-15):** o papel vem de `PAPEIS`, lista positiva revalidada em `ler_prs_abertos`; os pedaços do composto são palavras dessa lista; `<n>` é inteiro. Nenhum texto livre entra no `reason`.
4. **Erro:** `gargalo` não passa pelo `calado`, mas a entrada é a saída de `prs_parados` (sempre `#<n> <papel>`, ou `[]` quando a parte cala); `max(..., default=)` cobre a lista vazia. Sem caminho de exceção.
5. **Testes:** a classe `Gargalo` em `tests/test_vigia_parado.py` cobre o gargalo no aviso, a contagem além dos 3 mostrados, o empate e o ramo de falha da guarda (1 PR por papel, composto num PR só, lista vazia), e confere a forma inteira pelo `REASON_DO_TIME_PARADO`, que ganhou o trecho do gargalo com o papel por lista positiva. Os dois testes antigos que tinham 2 ou mais PRs do mesmo papel foram atualizados com o texto novo, sem afrouxar a asserção (igualdade exata).
6. **Mutantes:** a guarda `hooks/vigia.py:796` (`n < 2`) está declarada em `tests/mutantes/v049-vigia-parado-conta-pedidos.json`, é a única linha de guarda do diff e a cobertura confere (`forge-mutante --cobertura --base 5c7addc93`: coberta, declarada). O `forge-mutante` local recusou pela carga da máquina (load1/nproc 1.00, teto 0.75); o job do CI `mutação (specs do diff)` passou no head. Sondei à mão, numa cópia fora do clone, só com os 3 módulos afetados: `n < 1` cai no teste do ramo de falha; o desempate trocado (`reversed` na ordem) cai no teste de empate; a chave `(n, nome)` cai no teste dos 50 PRs do F4.
7. **Afrouxa-regra:** o afrouxamento **não é real**. A emenda acrescenta uma parte de forma fixa ao `reason` de uma exceção que já existia (item 7); o gatilho do `block` não muda, o hook segue no grupo que só avisa, o teto de 280 caracteres e a lista positiva valem para a parte nova. A marca no título é a de procedimento, porque o texto do item 7 da ADR 0003 mudou, como nos PRs do vigia (#786) e do F4 (#931). O rótulo segue com o dono (`R-DECISAO`).
8. **Catraca:** está vermelha também por outro motivo, não só pelo rótulo: a conferência recusa o corpo do PR sem `## Projeto de origem` e `## Como medir` preenchidos (`R-CONTRIB`, log da catraca do run 50576291085). É texto do PR, sem commit novo: pendência do autor antes do merge, fora deste parecer.
9. **Commit:** um só, Conventional Commits em português, com o fragmento `changelog.d/` e a atribuição.

Testes afetados rodados no clone de revisão: `tests.test_vigia_parado`, `tests.test_hook_vigia` e `tests.test_hook_vigia_f4`, 88 testes, OK.

- ci: 81760dae3991ae7bf10d7494458e95503f9b60fd verde
Fora `bateria (pareceres)`, `bateria` e `catraca` (PARECER-LE-O-CI): suíte 10/10, instalação, mutação, teto de pulados e árvore provada verdes no head.
