---
tipo: review
contrato: 1
pedido: release-0.49.5
branch: melhoria/release-0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: release-0.49.5

Etapa E2.1: a leva inteira da 0.49.5 contra a `main` (`origin/main` 0cf98b97, base de merge 9fb03eb3) até o merge da marca ac420853 (#1370), num parecer só. Li também o topo da `develop` 74b27f6d (#1374, só os 4 pareceres da promoção da 0.49.4/0.49.5, sem código). Sem suíte local (roda no CI, `R-REVIEW`) e sem mutação local (ficou nos PRs da leva); rodei só o teste da marca.

- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde

## CI
Run 48393218516 (CI, push na `develop`) no ac420853: `completed success`; jobs "árvore do PR já provada (push na develop)" e "checagem rápida (push na develop)" `success`, os demais pulados porque a árvore já foi provada no PR. O #1370 (head 1b679017, `MERGED` em ac420853) tem 21 checks `SUCCESS` e 5 `SKIPPED` no `gh pr checks 1370`. O topo 74b27f6d tem o run 48445017485 `completed success`.

## Conferido na marca (d7b4d56a, E1.1229)
- Manifestos: `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3` em 0.49.5; a `main` está em 0.49.4 (patch).
- CHANGELOG: `[Não publicado]` vazio (`CHANGELOG.md:5`), seção `[0.49.5] - 2026-12-09` (`CHANGELOG.md:7`) com 20 linhas `- ` (Adicionado 6, Alterado 3, Corrigido 11). A primeira linha `- ` de cada um dos 20 fragmentos apagados pela marca (lidos em `d7b4d56a~1`) está na seção (`grep -qxF`, ok 20, falta 0).
- O commit da marca são os 2 manifestos, o `CHANGELOG.md` e os 20 fragmentos apagados (23 arquivos); `changelog.d/` só com o `README.md`.
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.4 | versão da release: 0.49.5", rc=0.
- Teste da marca: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog`: 102 testes, OK.

## Conferido na leva (origin/main..74b27f6d)
- Primeira linha: 22 merges de PR, todos `MERGED` na `develop`, sem commit direto: os 20 itens (#1340, #1345, #1348 a #1358 sem #1359, #1360 a #1364, #1368, #1369), a marca #1370 e os pareceres da promoção #1374. Os 20 ramos dos itens batem um a um com os 20 fragmentos apagados pela marca.
- A `main` não tem conteúdo fora da base de merge (`git diff 74b27f6d...origin/main` vazio).
- Pareceres na árvore do ac420853: 64 arquivos novos em `docs/reviews`, `docs/qa`, `docs/security` e `docs/devops` (review, QA e segurança dos 20 itens e do #1370, mais o devops do #1340, que toca `.github/workflows/ci.yml`), todos `parecer: aprovado`. Não refiz os reviews dos itens; vale o portão de cada um.
- Código fora de testes e docs (`git diff --stat origin/main ac420853`): `scripts/abrir-pedido-release.py` (+152, novo), `bin/forge-mutante` (+88), `hooks/agentes.py` (+67), `.github/workflows/ci.yml` (+52), `bin/forge-check` (+48), `bin/forge-fechar` (+34), `hooks/parecer.py` (+11), `bin/forge-testes`, `bin/forge-abrir-pr`, `bin/forge_erros.py`, `bin/forge-changelog`, `hooks/_comum.py` (12 arquivos, +426 −51). Li os diffs dos três hooks: o #1362 só põe `gh pr ready` no conjunto que ganha o `PRAZO_DO_MERGE_S` (a decisão é o mesmo `verificar`, o prazo vencido segue recusando); o #1363 é o único afrouxamento (tabela abaixo); o #1369 troca, sem leitura anterior, a razão acumulada de `cpu.stat` por dois instantes a 1 s um do outro.
- `git diff --check origin/main ac420853`: 6 linhas com espaço no fim em `tests/test_corpus_tipos_reais.py` (#1352), só em teste (A1).

## Regras afrouxadas
Os 9 PRs da leva com o rótulo `afrouxa-regra` (`gh pr view`, iguais aos do corpo do #1370), o controle tocado e o que o PR declara:

| PR | Item | Controle tocado | Regra | Declarado no PR |
|---|---|---|---|---|
| #1340 | E1.1060, JSON de publicações do PR | `.github/workflows/ci.yml` | R-CONFORMIDADE | Sem afrouxamento real: aperta, o passo lê com o mesmo token de leitura (falha fechada). |
| #1345 | E1.1090, volta pelos logs do PQ por pedido | `bin/forge-check` | R-CONFORMIDADE | Não afrouxa: só muda o nome e a pasta do log que o gerador escreve. |
| #1350 | E1.1105, parecer mandado lê os autores da volta | `bin/forge-check`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real: só aperta a conferência. |
| #1353 | E1.1119, PQ de CI do parecer | `bin/forge-check`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real: só muda o texto que o gerador imprime. |
| #1356 | E1.1133, `--conferir --trecho` | `bin/forge-mutante` | R-CONFORMIDADE | Sem afrouxamento real: opção nova do `--conferir`. |
| #1357 | E1.1140, script abre o pedido da release | `bin/forge-testes`, `scripts/abrir-pedido-release.py` | R-CONFORMIDADE | Não afrouxa: script novo que só grava um arquivo novo, sem sobrescrever. |
| #1362 | E1.1161, prazo longo no `gh pr ready` | `hooks/parecer.py`, `hooks/_comum.py` | R-CONFORMIDADE | Sem afrouxamento real: decide o mesmo, só deixa de recusar por lentidão entre 3 e 7,5 s. |
| #1363 | E1.1160, total da máquina pelos `teto_agentes` | `hooks/agentes.py` | **R-TETO** | **Afrouxa**: o total da máquina passa do nproc à soma dos `teto_agentes` dos projetos ativos, por decisão do dono de 09/12 08:08 (1a, no pedido v049); a trava de memória segue; critério de reversão no PR (queda do container ou memória no piso com 12 agentes). |
| #1364 | E1.1159, PQ da entrega pelo `forge-check` da cópia | `bin/forge-check`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real. |

Dos 9, só o #1363 afrouxa de fato, com a decisão do dono e o critério de reversão; vale só quando a memória é medida e todos os projetos ativos têm `teto_agentes`, senão a máquina fica no total de antes. O #1369 toca `hooks/agentes.py` sem o rótulo e declara "sem afrouxamento real (catraca)": corrige a razão acumulada que ficava alta para sempre; a carga segue medida. A marca #1370 e o #1374 não tocam arquivo protegido.

## Achados
- A1 (recomendado) tests/test_corpus_tipos_reais.py:54 · seis linhas com espaço no fim (54, 56, 79, 83, 86, 88; `git diff --check origin/main ac420853`), vindas do #1352; só formato, em teste. Cartão: tirar os espaços e pôr `git diff --check` na checagem rápida.

## Parecer
Aprovado no ac420853. A marca junta os 20 fragmentos sem perda nem acréscimo, os dois manifestos batem com a seção `[0.49.5]` do CHANGELOG, a leva contra a `main` tem só PRs integrados com os pareceres aprovados, e o CI de push da `develop` na marca e no topo está verde. A tabela traz os 9 PRs com `afrouxa-regra`; só o #1363 afrouxa (R-TETO), por decisão do dono e com critério de reversão. O A1 é só formato e vira cartão.
