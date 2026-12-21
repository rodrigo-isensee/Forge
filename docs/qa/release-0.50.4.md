---
tipo: qa
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4
commit: 5f3869f6348d825720d777f359123b8a150d1ebc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: release-0.50.4 (PR 1629, marca da 0.50.4, E2.2)

Leva: origin/main..origin/develop no commit da marca, 23 PRs (#1602, 1603, 1604, 1606, 1607, 1608, 1610, 1612, 1613, 1614, 1616, 1617, 1618, 1619, 1620, 1621, 1622, 1623, 1624, 1625, 1626, 1627, 1628), mais o #1615 trazido pelo merge da develop (ver a revalidação ao fim). O diff da marca contra a develop (`1d6dff5bb`) é só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e a remoção de 23 fragmentos de `changelog.d/`; não há código novo. Cada PR da leva tem parecer de QA próprio na develop, que não reavaliei; aqui conferi a marca e a leitura do CI da leva.

- ci: 5f3869f6348d825720d777f359123b8a150d1ebc verde

`gh pr checks 1629` no `commit:`: verdes a suíte partes 1 a 10, teto de pulados, bateria passos, pareceres, python 3.14, verificações longas, suíte verde (falta parecer), instalação, mutação (lista das specs e specs do diff), árvore já provada, catraca e catraca (conferência). Pendente só `bateria (espera parecer)`, que espera este parecer, como previsto.

## Afrouxamento
afrouxamento real: sim

Os 9 PRs com o rótulo `afrouxa-regra` no GitHub conferem com a lista do corpo do PR 1629 (#1626 e #1627 sem rótulo).

| PR | Regra | Rótulo | Afrouxamento real (corpo do PR de origem) |
|---|---|---|---|
| #1606 | R-CONFORMIDADE | sim | sim, na grafia (crase só citada deixa de ser destino opaco; 445 recusas reais rodadas sem recusa nova, segurança E1.3008) |
| #1621 | R-CONFORMIDADE | sim | sim (duas fixtures de recusa passam a liberar: linha com `$?` só impresso) |
| #1603 | R-CONFORMIDADE | sim | sim (testes do prune do fechar substituídos pelos do limpar) |
| #1602 | R-CONFORMIDADE | sim | não (aperta o gerar; rótulo pela catraca) |
| #1614 | R-CONFORMIDADE | sim | não (catraca) |
| #1619 | proposta | sim | não (só soma um aviso) |
| #1620 | R-CONFORMIDADE | sim | não (recusa e texto iguais até `Corrigir:`) |
| #1622 | semáforo | sim | não |
| #1623 | R-CONFORMIDADE | sim | não (tira do brief sem Bash provas que o papel não roda) |

O aceite de #1603, #1606 e #1621 é do dono pelo rótulo (já aplicado); este parecer não o substitui.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.50.4 em `plugin.json` e `dev/plugin.json`, main em 0.50.3 | CT-01 leitura dos dois manifestos e de `origin/main` | n/a | passou |
| CHANGELOG com `## [0.50.4]`, `## [Não publicado]` vazio, 23 entradas para os 23 PRs, sem fragmento além do README | CT-02 contagem das linhas da seção; `ls changelog.d` | vazio | passou (23 linhas; só README; no head novo, mais a linha do #1615) |
| `test_changelog` e `test_pesos_teto` | CT-03 `python3 -m unittest tests.test_changelog tests.test_pesos_teto` | máximo de peso por módulo | passou (104 testes OK) |
| Marca sem código novo | CT-04 `git diff --name-only origin/develop..HEAD` | n/a | passou (3 arquivos de versão e fragmentos) |
| CI do head verde | CT-05 `gh pr checks 1629` | n/a | passou, salvo `bateria (espera parecer)`, que depende dos pareceres |
| Mutação da leva | CT-06 CI `mutação (specs do diff)` e `(lista das specs)` | guardas mudadas | passou no CI; sem `bin/forge-mutante` à mão (a marca não muda guarda) |
| Tabela das regras afrouxadas confere com os rótulos | CT-07 `gh pr list` rótulos × corpo do PR 1629 | n/a | passou (9 de 23) |

Vermelho antes do verde: não se aplica (a marca não traz teste novo; os de cada PR têm o vermelho nos pareceres deles).
Janela de carga: sem rodada local pesada, só 104 testes e leituras; a suíte inteira foi lida no CI.

## Revalidação do delta (fe8e3508 até 5f3869f6)
Motivo: `forge-check parecer delta` deu `revalida: sim` porque `changelog.d/v049-copia-apaga-ao-enviar.md` mudou. O delta próprio da branch são dois commits: 70a9f2b0 (merge da develop 5ab147a, que traz só o PR 1615, já aprovado em QA na volta 3) e 5f3869f6 (`CHANGELOG.md` +1 linha em "Adicionado"; fragmento do 1615 apagado, texto igual ao da linha). O código do 1615 (`bin/forge-copia`, testes, mutantes) veio da develop, sem reavaliar aqui. À mão: `python3 -m unittest tests.test_forge_copia_varrer`, 85 testes, OK. `gh pr checks 1629` no head 5f3869f6: tudo verde (suíte partes 1 a 10, teto de pulados, bateria passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer, instalação, mutação, catraca, catraca conferência); pendente só `bateria (espera parecer)`, que espera este parecer. A tabela de afrouxamento não muda: o 1615 não afrouxa regra. Bugs: 0.
