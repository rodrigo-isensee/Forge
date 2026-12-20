---
tipo: qa
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 6272b104dfdb51a0a9412362be5771dafe85a410
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: release-0.50.3 (PR 1605, marca da 0.50.3, E2.7, volta 2)

Leva: origin/main..marca (24 PRs, #1573 a #1600), sem código novo na marca. Volta 1 (já aprovada): pesos do CI divididos em `tests/pesos-d4.json` (maior peso 224.1 s, sob o teto de 225 s) e a linha AR-16. Volta 2: o delta desde `1fb0dbb5` (`forge-check parecer delta`) no domínio do QA é só a linha do #1601 (válvula de `hooks/segundo_plano.py`, P1c) em `CHANGELOG.md`, na seção `### Corrigido` da 0.50.3, e a remoção do fragmento `changelog.d/v049-agente-preso-shell.md` (6272b104). O código e os testes do #1601 vieram da develop pelo merge `3b6f7ada` e têm parecer próprio; não os reavaliei. Em `changelog.d` fica só o README (CT-02 segue valendo).

- ci: 6272b104dfdb51a0a9412362be5771dafe85a410 verde

CI do próprio `commit:` `6272b104` (run 50575784584, `headSha` conferido): verdes a suíte partes 1 a 10, teto de pulados, bateria passos, python 3.14 e verificações longas, instalação, mutação nas duas formas e árvore já provada, mais o workflow Catraca (catraca e conferência); só `bateria` e `bateria (pareceres)` falharam, as duas que esperam os pareceres, como previsto. Os commits depois de `6272b104` só trazem pareceres.

## Afrouxamento
afrouxamento real: sim

| PR | Regra | Rótulo `afrouxa-regra` | Afrouxamento real (corpo do PR 1605) |
|---|---|---|---|
| #1579 | R-CONFORMIDADE | sim | sim (recusa linha DECISÃO DO DONO à mão) |
| #1581 | R-CONFORMIDADE, R-BRIEF | sim | sim (selo em paralelo sem quebra) |
| #1583 | R-CONFORMIDADE, R-QA | sim | sim (guarda `if` do selo, ramo provado por mutante) |
| #1578, #1582, #1589, #1591, #1593, #1597 | rótulo sem afrouxamento real declarado | sim | não declarado; não reavaliei (cada PR tem parecer próprio) |

A tabela do corpo do PR 1605 foi corrigida na volta 1; os 9 PRs carregam `afrouxa-regra` e a tabela bate com os rótulos (o delta da volta 2 não os mexe).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.50.3 em plugin.json e dev/plugin.json, main em 0.50.2 | CT-01 leitura dos manifestos | n/a | passou (plugin.json em 0.50.3; o delta da volta 2 não toca manifestos) |
| CHANGELOG com `## [0.50.3]`, `## [Não publicado]` vazio, sem fragmento | CT-02 leitura | vazio | passou (só README em changelog.d; a linha do #1601 está em `### Corrigido` da 0.50.3) |
| Pesos do CI dentro do teto por módulo (R-TETO) | CT-03 `test_pesos_teto` no CI do `commit:` `6272b104` | máximo 225 s por módulo | passou (maior peso 224.1 s; partes 1 a 10 verdes) |
| CI do head verde | CT-04 `gh pr checks 1605` | n/a | passou no `commit:` `6272b104`, salvo `bateria` e `bateria (pareceres)`, que dependem dos pareceres |
| AR-16 gravado no formato de `achados-recorrentes.md` | CT-05 leitura do delta | n/a | passou (linha `AR-16 · review · ... · vezes: 2`; fora do delta da volta 2) |
| Mutantes da leva | CT-06 CI `mutação (specs do diff)` e `(lista das specs)` | guardas mudadas | passou no CI; sem `bin/forge-mutante` à mão (o delta de QA não muda guarda) |

Vermelho antes do verde: não se aplica (o delta de QA é uma linha de documento; os testes do #1601 trazem o vermelho no parecer dele).
Janela de carga: sem rodada local; a verificação foi só pelo CI.
