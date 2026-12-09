---
tipo: review
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4
commit: 495f6eff38469c1c8219de6c93038a8018800c44
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: release-0.49.4

Etapa E2.1: a leva inteira da 0.49.4 contra a `main` (`origin/main` 5d5312b2, base de merge cb5bf17b, até o topo da `develop` 495f6eff, merge do #1342 com a marca), num parecer só. Sem suíte local (roda no CI, `R-REVIEW`) e sem mutação local (ficou nos PRs da leva); rodei só o teste da marca.

- ci: 495f6eff38469c1c8219de6c93038a8018800c44 verde

## CI
Run 48190989177 (CI, push na `develop`) no 495f6eff: `completed success` (`gh run list --branch develop --commit 495f6eff…`); jobs "árvore do PR já provada (push na develop)" e "checagem rápida (push na develop)" `success`, os demais pulados porque a árvore já foi provada no PR. O #1342 (head 1b1183bc, `MERGED`) tem 21 checks `pass` e 5 pulados no `gh pr checks 1342`.

## Conferido na marca (5ddafdcb, E1.1076)
- Manifestos: `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3` em 0.49.4; a `main` está em 0.49.3 (patch).
- CHANGELOG: `[Não publicado]` vazio (`CHANGELOG.md:5`), seção `[0.49.4] - 2026-12-08` (`CHANGELOG.md:7`) acima da `[0.49.3]`, com 15 linhas `- ` (Adicionado 5, Alterado 2, Corrigido 8). A linha de cada um dos 15 fragmentos apagados pelo commit da marca (lidos em `5ddafdcb~1`) está na seção (`grep -qxF`, 15 ok, falta 0).
- O commit da marca são os 2 manifestos, o `CHANGELOG.md` e os 15 fragmentos apagados (18 arquivos); `changelog.d/` só com o `README.md`.
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.3 | versão da release: 0.49.4", rc=0; `git diff --check origin/main 495f6eff`: limpo.
- Teste da marca: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog`: 102 testes, OK.

## Conferido na leva (origin/main..495f6eff)
- Primeira linha: 17 merges de PR, todos `MERGED` na `develop`, sem commit direto: os 15 itens do CHANGELOG (#1319, #1320, #1324, #1325, #1327, #1329, #1331 a #1339), o #1328 (pareceres da promoção da 0.49.3, sem fragmento) e o #1342 (marca). Cada linha da seção 0.49.4 casa com um item; os 15 batem.
- A `main` não tem conteúdo fora da base de merge (`git diff 495f6eff...origin/main` vazio; só merges de promoção).
- Pareceres na árvore: review, QA e segurança de cada um dos 15 itens, do #1328 e do #1342 (51 arquivos), os 3 `release-0.49.3-promocao` trazidos pelo #1328 e o devops do #1331 (`.github/pull_request_template.md`), 55 arquivos, todos `parecer: aprovado`. Não refiz os reviews dos itens; vale o portão de cada um.
- Código fora de testes e docs: `bin/forge-check` (+50 −21), `bin/forge-mutante` (+78 −7), `scripts/jarvis-forge` (+55 −4), `tests/catraca.py` (+36), `bin/forge-testes` (+29 −10), `bin/forge-copia` (+6 −1), `hooks/recibo.py` (+4 −2), modelo do PR (+6). Li os diffs de `hooks/recibo.py` e do modelo do PR: o `N` aceita `sem contagem` só no lugar do número, e as duas seções novas do modelo são opcionais, como o CHANGELOG diz.
- O corpo do #1342 lista os 15 itens e a tabela das regras afrouxadas e deixa de fora #1340 e #1341, ainda `OPEN`.

## Regras afrouxadas
Os 6 PRs da leva com o rótulo `afrouxa-regra` (`gh pr view`), o controle tocado e o motivo dado no PR:

| PR | Item | Controle tocado | Regra | Motivo no PR |
|---|---|---|---|---|
| #1327 | E1.1000, worktree recusada manda usar o clone | `bin/forge-copia`, `bin/forge-testes` (MAPA) | R-CONFORMIDADE | Não afrouxa: só muda a mensagem de uma recusa existente; rc 1, nada criado nem apagado. |
| #1324 | E1.984, janela de carga no parecer de QA | `skills/qa-testing/SKILL.md`, `bin/forge-testes` (MAPA) | R-CONFORMIDADE | Não afrouxa: acrescenta uma condição ao parecer de velocidade e de E2E; nenhuma regra, invariante ou teto muda. |
| #1320 | E1.960, `movimento --topo` | `bin/forge-check` (`movimento`) | R-CONFORMIDADE | Não afrouxa: opção nova de posição da linha; as recusas seguem antes e iguais. |
| #1332 | E1.1015, marca não bloqueia pela origem puxada | `bin/forge-check` (`proximo`) | R-CONFORMIDADE | Não afrouxa: o `proximo` só lê e nenhum portão lê a saída; só a origem da marca `release-<n>.<n>.<n>` aceita as colunas de Em andamento a Pronto; o resto segue exigindo Pronto. |
| #1336 | E1.1033, a recusa da entrega diz a causa | `bin/forge-check` (`entrega`, aviso de versão) | R-CONFORMIDADE | Sem afrouxamento real (linha `Rótulo:`): só o texto das duas recusas muda; rc, `resultado: não cumpriu` e o estado `erro` iguais. |
| #1338 | E1.1045, conferência pura da publicação | `tests/catraca.py` (PROTEGIDOS) | R-CONFORMIDADE | Não afrouxa: função nova sem chamador e testes; o rótulo vem do arquivo protegido. Critério de reversão no PR. |

Dos 6, nenhum afrouxa de fato: #1327 e #1336 mudam só texto de recusa, #1324 e #1320 acrescentam, #1338 fica dormente, e #1332 abre a dependência só para a marca, num comando que nenhum portão lê. O rótulo vem do arquivo de controle tocado.

## Parecer
Aprovado no 495f6eff. A marca junta os 15 fragmentos sem perda nem acréscimo, os dois manifestos batem com a seção do CHANGELOG, a leva contra a `main` tem só PRs integrados com os pareceres aprovados, e o CI de push da `develop` no topo está verde. A tabela traz o motivo de cada um dos 6 PRs com `afrouxa-regra`, nenhum com afrouxamento real.
