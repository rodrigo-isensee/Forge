---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: b5224c3129ed949f8779b51f91f2434582ddff95
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 vigia-parado-conta-pedidos (E1.3003, PR 1607), revalidação

Escopo: o delta 81760dae..b5224c31 (`forge-check parecer delta`): `tests/test_vigia_parado.py` (empate), `tests/mutantes/v049-vigia-parado-conta-pedidos.json` (dois mutantes novos) e a frase do empate na ADR 0003 item 7. Nenhuma linha de `hooks/vigia.py` mudou. A rodada anterior (head 81760dae) reprovou por A1 e A2; o resto do parecer anterior vale (o código não mudou).

- ci: b5224c3129ed949f8779b51f91f2434582ddff95 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| gargalo só com 2 ou mais PRs no papel | `Gargalo.test_um_pr_por_papel_nao_tem_gargalo` | 1 PR por papel, composto com 3 papéis e 1 PR | passou; mutante da guarda `n < 2` morreu (CI) |
| o papel composto conta em cada um dos seus | `Gargalo.test_papel_com_dois_prs_vira_o_gargalo_no_aviso` | composto `review/QA` mais `QA` | passou; mutante sem `split("/")` (`hooks/vigia.py`, linha da contagem por papel) morreu: `FAILED (failures=2)` |
| o empate fica com o papel do PR de menor número (A1) | `Gargalo.test_empate_fica_com_o_papel_do_pr_de_menor_numero` | `#1 review, #2 review, #3 QA, #4 QA` e o espelho `QA, QA, review, review` | passou; mutante `reversed(parados)` (`hooks/vigia.py:792`) morreu: `FAILED (failures=1)` |
| dentro do mesmo PR composto o empate segue a ordem review, QA, segurança | `Gargalo.test_empate_no_mesmo_pr_composto_segue_a_ordem_do_composto` | dois PRs `review/QA` | passou |
| a contagem vê os PRs além dos 3 mostrados; `reason` no formato e no teto de 280 | `Gargalo.test_conta_tambem_os_prs_alem_dos_tres_mostrados`, `aviso_com_prs` | 7 PRs; 50 PRs | passou (CI) |
| A2: guardas de empate e de composto com mutante declarado | spec `tests/mutantes/v049-vigia-parado-conta-pedidos.json` | 3 mutantes, um por guarda do `gargalo` | declarados e mortos |

## Cenários e resultado real
- Os 3 mutantes da spec, conferidos contra as guardas do `gargalo` (`n < 2`, ordem da contagem, `split("/")`): cobrem todas as guardas mudadas no diff.
- `forge-mutante` local recusado por carga (conforme o brief); mutação à mão, em cópia, na classe `Gargalo` (`python3 -m unittest tests.test_vigia_parado.Gargalo`): base `OK`; contagem em `reversed(parados)`: `FAILED (failures=1)`; sem `split("/")`: `FAILED (failures=2)`. Arquivo restaurado, árvore limpa.
- CI no head: `mutação (specs do diff) (tests/mutantes/v049-vigia-parado-conta-pedidos.json)` verde (a mutação oficial, com os 3 mutantes) e `mutação (lista das specs)` verde.
- Vermelho antes do verde: os testes do delta mudam só a entrada de um teste existente e acrescentam um; o poder de decisão está provado pelos mutantes acima (o teste novo cai sob o mutante, passa no código real). O `--vermelho` da rodada anterior (4 de `Gargalo` provam na base) segue valendo, pois o código não mudou.

## CI
`gh pr checks 1607` no head b5224c31: `suíte 1 a 10`, `mutação (specs do diff)`, `mutação (lista das specs)`, `instalação (python 3.14)`, `bateria (passos)`, `bateria (pareceres)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `catraca (conferência)` e `catraca` verdes; só `bateria (espera parecer)` pendente (falta o parecer).

## O afrouxamento é real?
Formalmente sim (ADR 0003 item 7 e o formato fixo do `reason` ganham uma parte, que vai ao contexto do modelo); materialmente pequeno: papel de lista fixa e inteiro, sem texto livre, teto de 280 mantido, o hook segue só avisando. A catraca está verde no head; o rótulo do dono, se pedido, é decisão dele, não falha de QA.

## Melhoria vista
Teste de desempate com entrada simétrica passa por qualquer ordem de contagem; a checagem `--cobertura` do mutante não vê o que a lista declarada deixa de fora. Sem evidência nova nesta rodada além da já registrada.
