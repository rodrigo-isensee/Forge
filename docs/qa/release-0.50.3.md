---
tipo: qa
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 1fb0dbb527740ccac1ffe22fe1202374664fbed6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: release-0.50.3 (PR 1605, marca da 0.50.3, E2.7, volta 1)

Leva: origin/main..marca (24 PRs, #1573 a #1600), sem código novo na marca. Volta 1: o delta de `b407ffccf` a `1fb0dbb52` toca só `tests/pesos-d4.json` (módulo `test_conferencia_dois_pedidos` dividido em 97.4 s, `.AnexoDoBriefDoPortao` 53.5 s e `.ReprovadoEscondido` 104.8 s, no lugar de 255.7 s) e a linha AR-16 de `docs/engineering/achados-recorrentes.md`. O A1 do parecer anterior (pesos acima do teto de 225 s) está resolvido: o maior peso do arquivo agora é 224.1 s, sob o teto.

- ci: 1fb0dbb527740ccac1ffe22fe1202374664fbed6 verde via dfa1b96e81362c7ea3acc1ca8c0385c339c3aa4e

O run do `1fb0dbb5` foi cancelado pelos envios dos pareceres dos outros portões (o diff do descendente `dfa1b96e` é só de pareceres, três arquivos novos, G3.7). `gh pr checks 1605` no head `dfa1b96e`: verdes `suíte (python 3.12, partes 1 a 10)`, `teto de pulados`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)`, `mutação (lista das specs)`, `mutação (specs do diff)`, `árvore já provada na develop`; `bateria (espera parecer)` pendente, como previsto (espera os pareceres).

## Afrouxamento
afrouxamento real: sim

| PR | Regra | Rótulo `afrouxa-regra` | Afrouxamento real (corpo do PR 1605) |
|---|---|---|---|
| #1579 | R-CONFORMIDADE | sim | sim (recusa linha DECISÃO DO DONO à mão) |
| #1581 | R-CONFORMIDADE, R-BRIEF | sim | sim (selo em paralelo sem quebra) |
| #1583 | R-CONFORMIDADE, R-QA | sim | sim (guarda `if` do selo, ramo provado por mutante) |
| #1578, #1582, #1589, #1591, #1593, #1597 | rótulo sem afrouxamento real declarado | sim | não declarado; não reavaliei (cada PR tem parecer próprio) |

A tabela do corpo do PR 1605 foi corrigida na volta; os 9 PRs carregam `afrouxa-regra` e a tabela bate com os rótulos (conferido no parecer anterior; o delta não os mexe).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.50.3 em plugin.json e dev/plugin.json, main em 0.50.2 | CT-01 leitura dos manifestos | n/a | passou (plugin.json em 0.50.3; o delta não toca manifestos) |
| CHANGELOG com `## [0.50.3]`, `## [Não publicado]` vazio, sem fragmento | CT-02 leitura | vazio | passou (só README em changelog.d) |
| Pesos do CI dentro do teto por módulo (R-TETO) | CT-03 `test_pesos_teto` no CI do head (via `dfa1b96e`) | máximo 225 s por módulo | passou (maior peso 224.1 s; partes 1 a 10 verdes) |
| CI do head verde | CT-04 `gh pr checks 1605` | n/a | passou, salvo `bateria (espera parecer)`, que depende dos pareceres |
| AR-16 gravado no formato de `achados-recorrentes.md` | CT-05 leitura do delta | n/a | passou (linha `AR-16 · review · ... · vezes: 2`) |
| Mutantes da leva | CT-06 CI `mutação (specs do diff)` e `(lista das specs)` | guardas mudadas | passou no CI; sem `bin/forge-mutante` à mão (o delta não muda guarda) |

Vermelho antes do verde: não se aplica (o delta é de pesos e de documento, sem teste novo).
Janela de carga: sem rodada local; a verificação foi só pelo CI.
