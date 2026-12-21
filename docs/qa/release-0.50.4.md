---
tipo: qa
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4-reval
commit: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: release-0.50.4 (PR 1629, marca da 0.50.4, E2.2)

Leva: origin/main..origin/develop no commit da marca, 23 PRs (#1602, 1603, 1604, 1606, 1607, 1608, 1610, 1612, 1613, 1614, 1616, 1617, 1618, 1619, 1620, 1621, 1622, 1623, 1624, 1625, 1626, 1627, 1628), mais o #1615 trazido pelo merge da develop (ver a revalidação ao fim). O diff da marca contra a develop (`1d6dff5bb`) é só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e a remoção de 23 fragmentos de `changelog.d/`; não há código novo. Cada PR da leva tem parecer de QA próprio na develop, que não reavaliei; aqui conferi a marca e a leitura do CI da leva.

- ci: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8 verde via 3643d6980bccaef22a70de2b06dc3b313797b46d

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

## Revalidação (head 13b57cdd, E3.17, PR 1636)
Escopo: só o que o PR muda, sem código. Delta 771fbbc3..13b57cdd: `CHANGELOG.md` (+3 linhas), 3 fragmentos apagados de `changelog.d/` e os pareceres de devops, segurança e review. O head do PR (f9699254) só soma o parecer de review ao 13b57cdd (um arquivo no diff).
- CT-08 (as 3 linhas da seção `## [0.50.4]` iguais aos fragmentos apagados): lidas no diff, letra a letra: `v049-copia-manifesto-por-fd` (Corrigido, COPIA-LEVE-DISCO), `v049-g2-r11-lista-so-diminui` (Alterado) e `v050-retro-le-pedido-grande` (Alterado, afrouxa R-CONFORMIDADE, teto de 2 MB até 10/01/2027): passou. Cada linha está na subseção do cabeçalho do fragmento.
- CT-09: `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`; passou.
- CT-10: `python3 -m unittest tests.test_changelog`: 102 testes, OK.
- CT-11: pareceres de devops e de segurança aprovados (`commit: 771fbbc3`; o delta até o 13b57cdd é só changelog, fora do domínio deles) e o de review aprovado; lidos o frontmatter e a revalidação do review (`commit: 13b57cdd`, aprovado), sem reavaliar o código da leva.
- Afrouxamento: o #1634 (R-CONFORMIDADE, teto de leitura de 2 MB com prazo e volta sozinho) é afrouxamento real, por decisão do dono (21/12, O1), com o rótulo `afrouxa-regra`; entra na lista do corpo do PR de promoção. O #1630 e o #1632 apertam.
- Vermelho antes do verde e mutação: não se aplicam (nenhum teste ou guarda novo neste PR; os do #1630, #1632 e #1634 têm os deles nos pareceres da develop).
- Janela de carga: só 102 testes e leituras; a suíte foi lida no CI.
- `gh pr checks 1636` no f9699254: verde fora `bateria (pareceres)` (espera o parecer); o 13b57cdd foi substituído por esse head, cujo diff é só o parecer de review (G3.7).
- Bugs: 0.

## Revalidação (head 30d71c7e, E3.20, PR 1636)
Escopo: só o delta af6e3fd7..30d71c7e (E3.18: merge da develop com o PR 1633 e o fragmento anexado à seção 0.50.4). O código do 1633 (`bin/forge-testes` 2 linhas, `scripts/jarvis-forge`, testes e mutantes) veio da develop com os 3 pareceres dele; não o reavaliei.
- CT-12 (a linha do 1633 no CHANGELOG igual ao fragmento): a linha `jarvis-forge: a base de objetos do origin ... v049 E1.3180` está em Adicionado, letra a letra igual a `changelog.d/v049-jarvis-forge-base-abertura.md` da develop; 1 ocorrência no CHANGELOG; passou.
- CT-13: `python3 -I scripts/conferir-release.py --base origin/main`: `ok: changelog.d/ sem fragmentos pendentes`, versão base 0.50.3, release 0.50.4, rc=0; passou.
- CT-14 (os testes do 1633 no mapa do `bin/forge-testes`): o diff do mapa soma `test_jarvis_forge_base_abertura` à regra de `scripts/jarvis-forge`; o módulo existe em `tests/`; passou.
- CT-15: `python3 -m unittest tests.test_jarvis_forge_base_abertura tests.test_jarvis_forge_limpeza tests.test_testes_tocados`: 288 testes, OK (1 pulado por sandbox, o /proc de outro namespace, teste de medida de vaga fora do delta; vale como não rodado).
- Afrouxamento: o 1633 não afrouxa regra; a tabela não muda. Vermelho antes do verde e mutação: não se aplicam (o delta não traz teste nem guarda novos; o 1633 tem os dele no parecer da develop).
- Janela de carga, lida em `cpu.stat` do cgroup (`cpu.pressure` não existe): no fim da rodada, nr_throttled 50613 e throttled_usec 13985084559; só 288 testes de módulo, a suíte foi lida no CI.
- CI: o run do 30d71c7e foi substituído pelos pareceres seguintes; o CI de 3643d698 (diff contra o 30d71c7e só em `docs/security/release-0.50.4.md`) terminou `completed success`; `bateria (pareceres)`, `bateria` e `catraca` esperam os pareceres (G3.7).
- Bugs: 0.
