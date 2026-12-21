---
tipo: review
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4
commit: 5f3869f6348d825720d777f359123b8a150d1ebc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: release-0.50.4, leva da 0.50.4 contra a main (E2.1)

## Revalidação (head 5f3869f6)
- Delta lido: `forge-check parecer delta docs/reviews/release-0.50.4.md`, intervalo fe8e3508..5f3869f6 sem o que veio da base; no domínio só `CHANGELOG.md` (+1 linha no `### Adicionado` da 0.50.4) e o fragmento `changelog.d/v049-copia-apaga-ao-enviar.md` apagado; `revalida: sim` por esse fragmento.
- 70a9f2b0 (merge da `origin/develop` 5ab147a0): traz só o #1615. Os arquivos de `git diff 39b8cbfa 70a9f2b0` são os 23 do PR 1615 (`diff` com `gh pr view 1615 --json files` vazio) e `git diff a867abd7 70a9f2b0 -- bin/forge-copia tests/test_forge_copia_varrer.py` sai vazio: o código é o do head mesclado, aprovado em review, QA e segurança na volta 3 (head 59165572; o a867abd7 só soma os 3 pareceres). A `origin/develop` segue em 5ab147a0, ancestral do head.
- 5f3869f6 (`forge-changelog release --anexar 0.50.4`): a linha nova é o texto do fragmento, igual letra a letra; `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`. Versões seguem 0.50.4.
- Marca `[afrouxa-regra: ...]` no `CHANGELOG.md`: a linha do #1615 não a traz porque o fragmento dele não a trazia; a do #1603 (afrouxamento real) também não. Nenhuma regra a exige no `CHANGELOG.md`: o lugar oficial do sinal é o título do PR (`docs/fechamento-integrador.md`, passo 5), e o #1615 a tem no título. A lista que vale para a main é a tabela abaixo, no PR `homolog` → `main`.
- Corpo do PR 1629: "10 de 24" confere com os rótulos lidos (`gh pr view 1615`: `afrouxa-regra`, título com `[afrouxa-regra: ordem do dono 18/12 14:00]`), os 9 de antes mais o #1615.
- A leva passa a 24 PRs; no escopo e no checklist abaixo, onde diz 23, vale 24 com o #1615.

## Escopo lido
- Commit revisado: fe8e3508, head do PR 1629 (marca da 0.50.4, base `develop`, Base-sha 1d6dff5b), numa cópia própria (`forge-copia clone --revisao`); o revisor não é o autor da marca.
- Leva: `git log --first-parent origin/main..fe8e3508` dá 21 merges (#1602 a #1628, sem #1605, #1609, #1611 e #1615), a marca (07ffcc94), o merge da develop (62543a0b) que traz #1626 e #1627, e o fe8e3508 que junta os fragmentos deles: 23 PRs. `git diff origin/main 24c36577^1` sai vazio: a `main` (9020fa93) tem a árvore da marca da 0.50.3, então o conteúdo da leva é o desses 23 PRs mais os commits da marca.
- Leva atualizada: a `develop` remota está em 1d6dff5b (merge do #1626), ancestral do fe8e3508 (`git merge-base --is-ancestor origin/develop fe8e3508`); o contador 23 de 20 é esta leva inteira. A marca não precisa ser refeita; só precisa se a `develop` andar antes da promoção.
- Commits depois do Revisar-sha no PR (06cd22f8, d556372d): só `docs/devops/release-0.50.4.md` e `docs/qa/release-0.50.4.md`.
- Código de controle tocado (`git diff --stat origin/main fe8e3508`, fora testes e docs): `bin/forge-check`, `bin/forge-fechar`, `bin/forge-mutante`, `bin/forge-testes`, `bin/forge_semaforo.py` (novo), `bin/forge_pronto.py`, `bin/forge-vigiar-ci`, `bin/forge-contador`, `bin/forge-status`, `hooks/conformidade.py`, `hooks/_comum.py`, `hooks/parecer.py`, `hooks/vigia.py`, `hooks/segundo_plano.py`, `hooks/hooks.json`, `.githooks/pre-push` (1 linha), `docs/regras/R-REVIEW.md`, `docs/adr/0003`. Nenhuma mudança em `tests/config.json`, `.github/` nem `tests/catraca.py`.
- Lido o diff de cada merge (`git diff <merge>^1 <merge>`) nos arquivos de controle, e as remoções de teste e de spec de mutante dos PRs rotulados.

## Checklist
1. Marca: os 23 fragmentos de `changelog.d/` na `origin/develop` batem 1 a 1 com as 23 branches mescladas (`diff` dos nomes vazio); as 23 linhas `- ` dos fragmentos estão todas entre as acrescentadas ao `CHANGELOG.md` (`comm -23` vazio), na seção `## [0.50.4] - 2026-12-20` abaixo de `[Não publicado]`, sem linha antiga removida. `bin/forge-changelog conferir-release`: ok, `changelog.d/` só com o `README.md`. Versão 0.50.3 para 0.50.4 nas duas `plugin.json` (patch), maior que a da `homolog` (0.50.3).
2. Rótulos lidos por `gh pr view` nos 23 PRs: `afrouxa-regra` em #1602, #1603, #1606, #1614, #1619, #1620, #1621, #1622 e #1623, a mesma lista do corpo do PR 1629. O #1607 cita `[afrouxa-regra: ADR 0003 item 7]` no título e nunca teve o rótulo (eventos do PR: só `ready_for_review` e `merged`); a catraca dele passou e o diff não afrouxa (tabela abaixo).
3. Correção dos diffs: `id_impresso` (#1614) e `pedida` (#1620) existem antes do uso; o `copia_da_marca` (#1624) para antes do `config` e do `checkout` se o `git init` ou o `fetch` falham e mantém o hook de envio (core.hooksPath local, global ou do sistema, senão o `hooks/` comum; `R-VERIFY`); o `pedir_a_vez` do `forge-testes` (#1622) avisa só na causa do prazo, como antes; o `juntar_paginas` (#1625) sempre avança e recusa página que não é lista; o F-rc (#1621) não aceita `$?` entre aspas duplas, em `$(`, crase, `printf -v` nem redirecionamento colado, e a linha volta inteira às regras com `$?` trocado por 0.
4. `docs/regras/R-REVIEW.md` (#1618): a linha "Outra instância revisa" vira trecho do 1.º item, sem perder conteúdo; o rótulo `afrouxa-regra` entra no item da passada. A seção de simulação de merge sai da skill `ci-cd` para `skills/qa-testing/comandos.md:44`, que tem os três passos.
5. Testes tocados pela marca nesta cópia: `python3 -m unittest tests.test_pesos_teto tests.test_changelog`: OK (104 testes). Pesos não regerados, sem chave acima do teto (CI verde, abaixo).
6. Commits da marca no padrão (`chore(release)`) e com a etapa (E1.3152).

## Regras afrouxadas da leva
Lido no diff de cada merge, não só no rótulo.

- afrouxamento real: sim

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1602 | `bin/forge-check` (`base_local_atrasada`) | sim | não | aperta: o `brief gerar` recusa a `origin/<base>` local diferente do remoto; sem rede, só avisa |
| #1603 | `bin/forge-fechar` (passo 7) | sim | sim | a worktree sai pelo `forge-copia limpar`, não mais pelo `git worktree remove` sem `--force`, que recusava a worktree suja na hora; o limpar confere antes da troca de nome e não depois (A1); saem os testes do prune e `tests/mutantes/worktree-orfas.json`. O prune automático sai (aperta) |
| #1604 | `agents/devops-engineer.md` | não | não | texto; a trava de negócio fica completa |
| #1606 | `hooks/conformidade.py` (`so_citado`) | sim | sim | a palavra com `$` ou crase só entre aspas simples ou escapada, no nível 0, deixa de ser destino opaco; coberto pela decisão do dono de 15/12 (opção A) |
| #1607 | `hooks/vigia.py`, ADR 0003 item 7 | não (só no título) | não | a emenda acrescenta ao `reason` a parte fixa `gargalo <papel>: <n> PRs`, papel de lista fixa, mesmo teto de 280 |
| #1608 | `bin/forge-mutante`, `bin/forge_semaforo.py` | não | não | refatoração do pedido da vez; mesma política |
| #1610 | só teste | não | não | prefixo do teste instável |
| #1612 | `bin/forge_pronto.py` | não | não | a espera do rótulo sai 3, que nunca passa |
| #1613 | `hooks/hooks.json`, `hooks/segundo_plano.py` | não | não | aperta: liga o `segundo_plano` no SubagentHandback, com válvula e falha aberta |
| #1614 | `bin/forge-check` (cabeçalho `Pedido:`) | sim | não | fonte única do id; aperta |
| #1615 | `bin/forge-copia` (`varrer --apagar --entregues`) | sim | sim | no `--entregues` a cópia da fila `.soltar.jsonl` sai com o PR ainda aberto, sem as travas "sem PR aberto" e "uso há menos de 60 min" do `--enviadas`; ficam mudança, commit não enviado, agente vigente, processo, HEAD e inode da linha, ramo vivo no `ls-remote` e a recusa no sandbox; coberto pela ORDEM DO DONO de 18/12 14:00 (pedido v049 na pasta de estado, linha 467) |
| #1616, #1617 | specs de mutantes, skill | não | não | specs realinhadas; texto do brief |
| #1618 | `docs/regras/R-REVIEW.md`, skill `ci-cd` | não | não | reescrita sem perder item; acrescenta o rótulo |
| #1619 | `docs/propostas/` | sim | não | proposta de patch ao dono; o `pre-push` não muda |
| #1620 | `hooks/_comum.py`, `hooks/parecer.py` | sim | não | só o texto do contorno da recusa por prazo; recusa e motivo iguais |
| #1621 | `hooks/conformidade.py` (F-rc) | sim | sim | o `$?` só impresso por `echo`/`printf` depois da ação deixa de ser recusado; a linha volta às regras sem o `$?` (R1) |
| #1622 | `bin/forge-testes`, `.githooks/pre-push` | sim | não | refatoração; o `pre-push` passa a recusar o link em `bin/forge_semaforo.py` (aperta) |
| #1623 | `bin/forge-check` (`destino_sem_bash`) | sim | não | o brief ao destino sem Bash perde só os modelos de PQ que ele não roda; `tools:` ilegível mantém tudo (falha fechada) |
| #1624 | `bin/forge-fechar` (marca) | não | não | worktree trocada por clone com alternates, com o mesmo hook de envio |
| #1625 | `bin/forge-vigiar-ci` | não | não | aperta: lê todas as páginas do ruleset |
| #1626, #1627, #1628 | `bin/forge-contador`, `bin/forge-status`, modelo | não | não | aviso novo; marcas bidi trocadas por espaço; texto do modelo |
| #1629 (marca) | `CHANGELOG.md`, versões | sim | não | só a release |

Afrouxamento real em #1603, #1606, #1615 e #1621, todos rotulados; #1602, #1613, #1614, #1622 e #1625 apertam. O corpo do PR 1629 lista os 10 rotulados e deixa o afrouxamento real a este review: a tabela acima é a do PR `homolog` → `main`.

## Achados
- A1 (recomendado) bin/forge-fechar:1067 · O #1603 leva ao passo 7 a falha do cartão LIMPAR-E-GH-TOKEN-RECOMENDADOS (A2 da 0.50.3): o forge-copia limpar não confere a sujeira de novo no .lixo antes do rmtree (bin/forge-copia:720), e o git worktree remove sem --force, que saiu, a recusava. Ampliar o cartão ao fechar.

## Parecer
Aprovado no head 5f3869f6 (revalidação do delta; antes, aprovado em fe8e3508). A marca está correta: fragmentos, seção e versões conferidos, e os 24 PRs da leva passaram pelos próprios portões. Os afrouxamentos reais (#1603, #1606, #1615 e #1621) estão rotulados; o #1606 e o #1621 têm decisão do dono ou regra de reconferência, e o #1615, a ordem do dono de 18/12 14:00. O A1 é recomendado: amplia um cartão que já existe e não bloqueia.

- ci: 5f3869f6348d825720d777f359123b8a150d1ebc verde
  `gh pr checks 1629`, runs 50703824799 (CI), 50703824852 e 50703909569 (Catraca), pull_request no head 5f3869f6, success: as 10 partes da suíte, instalação, mutação (lista e diff), árvore já provada, baterias (passos, python 3.14, verificações longas, pareceres), catraca e catraca (conferência) em pass (24); `bateria (espera parecer)` aguarda os pareceres. Na rodada anterior: fe8e3508 verde (runs 50694503073 e 50696385977).
