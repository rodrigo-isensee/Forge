---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-parado-conta-pedidos
commit: 81760dae3991ae7bf10d7494458e95503f9b60fd
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 vigia-parado-conta-pedidos (E1.3003, PR 1607)

Escopo: o diff do head 81760dae contra a base 5c7addc93 (`hooks/vigia.py` com `gargalo`, `tests/apoio_time_parado.py`, `tests/test_vigia_parado.py` com a classe `Gargalo`, fixtures de `test_hook_vigia*`, ADR 0003 item 7, spec de mutantes, fragmento do changelog). Sem `docs/ux` nem contrato de API: as obrigações são as da ADR 0003 item 7 emendada (cartão PARADO-CONTA-PEDIDOS-ABERTOS) e a regra do teto do aviso. Classe C; passada única no mesmo head.

## Achados
- A1 (bloqueante) tests/test_vigia_parado.py:252 · Teste do empate com entrada simétrica: o mutante que conta reversed(parados) em hooks/vigia.py:792 sobrevive. Com #1 review, #2 review, #3 QA, #4 QA ele diria QA e o código diz review. Falta o caso assimétrico.
- A2 (recomendado) tests/mutantes/v049-vigia-parado-conta-pedidos.json:1 · A spec declara só um mutante (a guarda `n < 2`). As guardas de empate (ordem da contagem) e de papel composto (`split("/")`) ficaram sem mutante declarado; o do empate sobrevive (A1), o do composto morre.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ADR 0003 item 7: o gargalo só com 2 ou mais PRs no papel | `Gargalo.test_um_pr_por_papel_nao_tem_gargalo` | 1 PR por papel, vazio, composto com 3 papéis e 1 PR | passou; o mutante da guarda `n < 2` morreu |
| o papel composto conta em cada um dos seus | `Gargalo.test_papel_com_dois_prs_vira_o_gargalo_no_aviso` | composto `review/QA` mais `QA` | passou; mutante sem `split("/")` morreu (à mão) |
| a contagem vê os PRs além dos 3 mostrados | `Gargalo.test_conta_tambem_os_prs_alem_dos_tres_mostrados` | 7 PRs, 4 no papel | passou |
| o empate fica com o papel do PR de menor número | `Gargalo.test_empate_fica_com_o_papel_do_pr_de_menor_numero` | empate 2 a 2 | passou, mas sem poder de decisão (A1) |
| o `reason` segue o formato fixo e o teto de 280 | `Gargalo.aviso_com_prs` (regex `REASON_DO_TIME_PARADO` e `TETO_DO_AVISO`); `AvisoComPrsEPresos.test_cinquenta_prs_cabem_no_teto` | 50 PRs, papel de lista fixa | passou |
| a parte nova na ordem certa, antes do `preso` | `test_hook_vigia.AvisoUmaLeitura` e as fixtures do F4 | ordem das partes | passou |

## Cenários e resultado real
- Testes afetados, à mão: `python3 -m unittest tests.test_vigia_parado tests.test_hook_vigia tests.test_hook_vigia_f4`: 88 testes, OK. A suíte inteira não foi rodada aqui (máquina carregada); vale o CI.
- Vermelho antes do verde: `bin/forge-testes --vermelho 5c7addc93 --modulos tests.test_vigia_parado`: `vermelho: base=5c7addc93d9a head=81760dae3991`; os 4 de `Gargalo` provam (2 por asserção, 2 por API ausente); os 22 antigos passam na base, como devem.
- Mutante declarado: `bin/forge-mutante tests/mutantes/v049-vigia-parado-conta-pedidos.json` rodou (sem recusa por carga): `VPG1 · morreu · hooks/vigia.py:796`.
- Mutantes meus, à mão, em cópia: sem `split("/")` no papel composto, `FAILED (failures=1)` (morreu); contagem em `reversed(parados)`, `OK` (sobreviveu, A1).
- Prova de que o mutante é diferente: `vigia.gargalo(['#1 review','#2 review','#3 QA','#4 QA'])` dá `['gargalo review: 2 PRs']`; invertida a ordem, daria QA.
- Ordem de entrada: `ler_prs_abertos` ordena por número e só aceita papel de `PAPEIS` (lista fixa), então o `gargalo` nunca imprime texto livre; teto: a parte nova entra antes do `preso` e o corte do teto a tira inteira.
- Janela de carga (cgroup, `cpu.stat`): início usage_usec 101562252303, nr_throttled 172330; fim usage_usec 101573683391, nr_throttled 172330 (sem estrangulamento novo na rodada).

## CI
`gh pr checks 1607` no head: `bateria (pareceres)`, `bateria (passos)`, `suíte 1 a 10`, `mutação (specs do diff)` e `instalação` verdes; `catraca` e `catraca (conferência)` vermelhos; `bateria (espera parecer)` pendente (falta o parecer). A vermelha da catraca vem do texto do PR: o rótulo `[afrouxa-regra: ADR 0003 item 7]` pede o aceite do dono depois das 3 revisões.

## O afrouxamento é real?
Formalmente sim: a ADR 0003 item 7 e o formato fixo do `reason` (regex em `tests/apoio_time_parado.py`) ganham uma parte, que vai ao contexto do modelo. Materialmente é pequeno: a parte nasce de papel de lista fixa e de inteiro, nenhum texto livre entra, o teto de 280 e o sufixo ficam, o hook segue só avisando. Cabe ao dono aceitar o rótulo; não é falha de QA.

## Melhoria vista
Teste de desempate com entrada palindrômica passa por qualquer ordem de contagem: a checagem `--cobertura` do mutante não vê o que a lista declarada deixa de fora.
