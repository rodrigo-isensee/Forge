---
tipo: qa
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: fdcf3b71645bc9ca03dbbccb9eb256709b4c846c
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-19
---
# QA: release-0.50.3 (PR 1605, marca da 0.50.3, E2.2, leva contra a main)

Leva: origin/main..commit da marca (24 PRs desde a marca da 0.50.2, #1573 a #1600). A marca não tem código novo; o QA conferiu a marca em si e a leva pelos pareceres próprios de cada PR e pelo CI do head.

## Achados

- A1 (bloqueante) tests/pesos-d4.json:86 · pesos regerados na marca dão test_conferencia_dois_pedidos = 255.7 s (era 219.9 na develop), acima de 225 s (25% do teto); CI do head vermelho em `bateria` e parte 5/10. Regravar os pesos ou dividir o módulo.

## Afrouxamento
afrouxamento real: sim

| PR | Regra | Rótulo `afrouxa-regra` | Afrouxamento real (corpo do PR 1605) |
|---|---|---|---|
| #1579 | R-CONFORMIDADE | sim | sim (recusa linha DECISÃO DO DONO à mão) |
| #1581 | R-CONFORMIDADE, R-BRIEF | sim | sim (selo em paralelo sem quebra) |
| #1583 | R-CONFORMIDADE, R-QA | sim | sim (guarda `if` do selo, ramo provado por mutante) |
| #1578, #1582, #1589, #1591, #1593, #1597 | rótulo sem afrouxamento real declarado | sim | não declarado; não reavaliei (cada PR tem parecer próprio) |

Rótulos conferidos no GitHub: os 9 PRs carregam `afrouxa-regra`; a tabela do corpo do PR 1605 bate com os rótulos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.50.3 em plugin.json e dev/plugin.json, main em 0.50.2 | CT-01 leitura dos dois manifestos | n/a | passou |
| CHANGELOG com `## [0.50.3]`, `## [Não publicado]` vazio, sem fragmento (só README em changelog.d) | CT-02 leitura | vazio | passou |
| Pesos do CI dentro do teto por módulo (R-TETO) | CT-03 `test_pesos_teto` no CI do head | máximo 225 s por módulo | FALHOU (255.7 s) |
| CI do head verde | CT-04 `gh pr checks 1605` | n/a | FALHOU: `bateria` e parte 5/10; demais verdes (catraca, mutação das specs, instalação 3.14, partes 1-4 e 6-10) |
| Mutantes da leva | CT-05 `bin/forge-mutante` em 4 specs (c1-selo, copia-limpar-worktree, worktree-remove-segue-link, mescla-automatica-c4) | guardas mudadas | NÃO RODOU: máquina acima do teto (load1/nproc 1.00 > 0.75), "Nada foi executado"; não vale como aprovado. A cobertura por mutação fica nos pareceres e no CI `mutação (specs do diff)` dos PRs de origem. |

Vermelho antes do verde: não se aplica (a marca não traz teste novo).
Janela de carga: `cpu.pressure` ausente no cgroup; `cpu.stat` lido só no início (usage_usec 67428973525, nr_periods 263299); a carga do nó impediu os mutantes.

## Cenários e resultado real
CT-03 e CT-04, log do job 155920632463: `FAIL: test_nenhum_modulo_passa_de_25_por_cento_do_teto_do_job (modulo='test_conferencia_dois_pedidos')`, `Ran 1502 tests in 304.065s`, `FAILED (failures=1, guarda=1)`. Bug: `docs/qa/bugs/release-0.50.3-pesos-d4-modulo-acima-do-teto.md`. Sem a linha `ci: verde`, de propósito: o CI do head não está verde.
