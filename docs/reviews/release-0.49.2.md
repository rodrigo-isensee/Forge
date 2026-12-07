---
tipo: review
contrato: 1
pedido: release-0.49.2
branch: melhoria/v049-marca-0492
commit: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: release-0.49.2

Etapa E2.1: a marca da 0.49.2 (PR #1304, head c03e6b31) e a leva inteira contra a `main` (`origin/main` 46fbd738 até o head, 255 commits, 25 na primeira linha), num parecer só. Sem suíte local (roda no CI, `R-REVIEW`) e sem mutação local (fica no CI); rodei só o teste da marca.

- ci: c03e6b31c8e6ca0fd358cb646a73b33a07b84c94 verde

`gh pr checks 1304` no head c03e6b31: todos os checks `pass` (suíte 10/10, instalação, catraca e conferência, baterias, teto de pulados, árvore já provada), fora `bateria (espera parecer)`, pendente só pela falta do parecer (G3).

## Conferido na marca
- Manifestos: `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3` em 0.49.2; a `main` está em 0.49.1 (patch). O `marketplace.json` não tem campo de versão.
- CHANGELOG: `[Não publicado]` vazio (`CHANGELOG.md:5`), seção `[0.49.2] - 2026-12-07` (`CHANGELOG.md:7`) com 23 linhas `- ` (2 Adicionado, 1 Alterado, 20 Corrigido), acima de `[0.49.1]` (`CHANGELOG.md:35`). A linha de cada um dos 23 fragmentos apagados pelo commit da marca (lidos em `HEAD~1`) está na seção (`grep -qF`, 23 ok, falta 0).
- `changelog.d/` só com o `README.md`; o commit da marca são os 2 manifestos, o `CHANGELOG.md` e os 23 fragmentos apagados (26 arquivos); o corte 9206a573 é a `origin/develop` de agora (nada entrou depois).
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.1 | versão da release: 0.49.2", rc=0; `git diff --check origin/main HEAD`: limpo.
- Teste da marca: `python3 -m unittest tests.test_changelog`: 102 testes, OK. O resto vale pelo CI do head.
- Commit da marca c03e6b31 (E1.1): Conventional Commits em português, sem arquivo protegido (`R-FLUXO`, `R-VERIFY`).

## Conferido na leva (origin/main..head)
- 24 PRs, todos `MERGED` na `develop` (#1266, #1270, #1272 a #1274, #1276, #1277, #1279 a #1284, #1286 a #1293, #1295 a #1297); a primeira linha são os 24 merges e o commit da marca, sem commit direto fora de PR.
- Pareceres dos itens na árvore do head: 72 arquivos em `docs/reviews/`, `docs/qa/` e `docs/security/`, todos `parecer: aprovado` no frontmatter (fora o registro de bug `docs/qa/bugs/v049-fechar-wait-no-fim-trava-sob-carga.md`, que não é parecer). Não refiz os reviews dos itens; vale o portão de cada um.
- A tabela de PRs do corpo do #1304 bate com os merges da leva e com as 23 linhas da seção 0.49.2 (o #1286, do Dependabot, sem fragmento).
- Os trechos do dono que os testes da leva esperavam estão na leva: `.githooks/pre-push` (#1270) e `hooks/pesado.py` (#1266).
- Tamanho: `forge-check pr release-0.49.2 --previo --base main` mede 635 linhas de código na leva (A1).

## Regras afrouxadas
Os 12 PRs com o rótulo `afrouxa-regra` (`gh pr view`), o controle que a catraca cobrou e o motivo dado no PR:

| PR | Item | Controle tocado | Regra | Motivo no PR |
|---|---|---|---|---|
| #1274 | E1.671, a medida do teto conta link e gitlink | `bin/forge-check`, `bin/forge-fechar`, `bin/forge_tamanho.py`, `tests/catraca.py` | R-CONFORMIDADE | Aperta: link e gitlink em `bin/` e `scripts/` passam a contar; nada que contava deixa de contar. Rótulo só pelo arquivo de controle ("sem afrouxamento real (catraca)"). |
| #1272 | E1.670, brief cita a cópia já criada | `bin/forge-check` | R-CONFORMIDADE | Sem afrouxamento real: a catraca exige o rótulo por tocar `bin/forge-check`. |
| #1283 | E1.721, git_lido sem a config global | `bin/forge_pareceres.py` | R-CONFORMIDADE | Aperta: a config global e de sistema deixa de desviar o origin lido. Rótulo só pelo arquivo de controle. |
| #1270 | E1.645, FORGE_SEMAFORO_ESPERA_S não inteiro | `.githooks/pre-push` (trecho do dono) | R-CONFORMIDADE | Sem afrouxamento real: valor inválido cai no padrão de 300 s sem semáforo órfão; rótulo pelo arquivo protegido. |
| #1284 | E1.720, selo aceita branch só local | `bin/forge-check` | R-BRIEF, R-CONFORMIDADE | Afrouxamento real, declarado no título: a pré-condição `commit:` da R-BRIEF aceita branch só local com aviso e a ponta no `Revisar-sha:` (caso de abuso 8 da versao-034 E2 passa de reprovado a aviso). Decisão do dono de 06/12 08:00 e 08:01 (v049). |
| #1281 | E1.715, motivo do teto só visível | `bin/forge_tamanho.py`, `tests/catraca.py` | R-CONFORMIDADE | Aperta: o `teto: excedido` dentro de comentário HTML deixa de liberar o H1. |
| #1287 | E1.774, embrulho grava o código real | `skills/esperar-estado/SKILL.md` (protegido, R-TETO) | R-CONFORMIDADE | Sem afrouxamento real: o texto "sem `$?`" vira "sem `$?` sem aspas", alinhado ao que o hook já aceita (ADR 0011, emenda H1-1); rótulo pelo arquivo protegido. |
| #1288 | E1.781, recusa o log da rodada dirigida | `bin/forge-check` | R-CONFORMIDADE | Aperta: o log com `fora do diff:` deixa de valer como prova de mutação. |
| #1286 | Dependabot, setup-node 4.4.0 -> 7.2.0 | `.github/workflows/ci.yml`, `diario.yml` | R-CONFORMIDADE | Só o pino por SHA (8fccf151, conferido com a tag) e o comentário; parecer de devops no PR. Rótulo aplicado pelo Controlador (A2). |
| #1292 | E1.801, git sem textconv nem filtro clean | `bin/forge-check`, `bin/forge_pareceres.py` | R-CONFORMIDADE | Aperta: só soma chaves zeradas e uma opção; rótulo pelo arquivo de controle. |
| #1293 | E1.820, selar recusa etapa com pergunta aberta | `bin/forge-check` | R-BRIEF, R-CONFORMIDADE | Aperta: recusa nova no selo; a pergunta `tipo=afrouxa-regra` só avisa, porque o rótulo vem depois das 3 revisões. |
| #1295 | E1.832, pergunta aberta sem caixa | `bin/forge-check` | R-BRIEF, R-CONFORMIDADE | Aperta: fecha os furos A1 e A3 da segurança do #1293 (etapa em minúscula, `tipo=afrouxa-regra` sem o literal do rótulo). |

Dos 12, um afrouxa de fato (#1284, com a decisão do dono e o motivo no título); sete apertam (#1274, #1283, #1281, #1288, #1292, #1293, #1295); os outros quatro (#1272, #1270, #1287, #1286) pedem o rótulo só por tocar arquivo de controle ou protegido. A marca em si não toca arquivo protegido; o PR homolog -> main (E3.1) declara o afrouxamento real do #1284, não o "sem afrouxamento real" do corpo da marca.

## Achados
- A1 (recomendado) CHANGELOG.md:7 · `forge-check pr release-0.49.2 --previo --base main` mede 635 linhas de código na leva, acima do teto do H1; o corpo do #1304 não traz a linha. O PR homolog -> main (E3.1) deve trazer `teto: excedido, 635 linhas, <motivo>`.
- A2 (recomendado) .github/workflows/ci.yml:412 · O rótulo afrouxa-regra do #1286 foi aplicado pelo Controlador (Histórico do v049, 12:05 de 07/12), entre as decisões de 10:55 e 11:32 (rótulo só do dono) e a de 13:53; o PR homolog -> main deve dizer isso na tabela para o dono confirmar ao mesclar.

## Parecer
Aprovado no head c03e6b31. A marca junta os 23 fragmentos sem perda nem acréscimo, os dois manifestos batem com a seção do CHANGELOG, e a leva contra a `main` tem só PRs integrados, com os pareceres dos itens aprovados e o CI do head verde. A tabela acima traz o motivo de cada uma das 12 regras afrouxadas para o PR homolog -> main (E3.1). A1 e A2 são recomendados: entram no texto do PR da E3.1 e, o que sobrar, vira cartão depois do merge.
