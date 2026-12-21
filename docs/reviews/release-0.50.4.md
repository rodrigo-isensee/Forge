---
tipo: review
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4-reval
commit: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: release-0.50.4, leva da 0.50.4 contra a main (E2.1)

## Revalidação (head 30d71c7e, E3.19)
- Delta lido: `forge-check parecer delta docs/reviews/release-0.50.4.md` na cópia própria (head 30d71c7e): intervalo 13b57cdd..30d71c7e sem o que veio da base; no domínio só `CHANGELOG.md` (+1 linha no `### Adicionado` da 0.50.4) e o fragmento `changelog.d/v049-jarvis-forge-base-abertura.md` apagado; `revalida: sim`. Entre 13b57cdd e af6e3fd7 só pareceres (review, QA, devops, segurança).
- e9907b75 (merge da `origin/develop` d5126303): traz só o #1633 (`git log --first-parent 771fbbc3..origin/develop`). `git diff 331b6768 d5126303 -- scripts/jarvis-forge bin/forge-testes tests/test_jarvis_forge_base_abertura.py tests/test_jarvis_forge_limpeza.py tests/mutantes/v049-jarvis-forge-base-abertura*.json` sai vazio: o código é o do head aprovado nos 3 pareceres do #1633 (review, QA e segurança no 331b6768). A `origin/develop` segue em d5126303, ancestral do head.
- #1633 lido no diff: `bin/forge-testes` só acrescenta `test_jarvis_forge_base_abertura` ao mapa de `scripts/jarvis-forge` (aperta: mais teste roda); `scripts/jarvis-forge` ganha `atualizar_base` na abertura, `FORGE_BASE` validado (0 ou 1, senão sai 2), registro simbólico recusado, `umask 077`, `python3 -I`, teto de 120 s, falha aberta só para a abertura da sessão. Nenhuma guarda existente sai nem afrouxa; sem rótulo `afrouxa-regra` (`gh pr view 1633`), coerente.
- 30d71c7e (`forge-changelog release --anexar 0.50.4`): a linha nova é o texto do fragmento, igual letra a letra (`grep -xF` dentro da seção `## [0.50.4]`: 1); nenhuma linha removida. `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`, rc=0; `changelog.d/` só com o `README.md`. Versão segue 0.50.4.
- A leva passa a ter o #1633; a tabela abaixo o recebe (não afrouxa). A1 segue recomendado.
- Testes afetados: `python3 -m unittest tests.test_changelog tests.test_jarvis_forge_base_abertura`: OK (119 testes). A suíte fica com o CI do PR.

## Revalidação (head 13b57cdd, E3.16)
- Delta lido: `forge-check parecer delta docs/reviews/release-0.50.4.md` na cópia própria (head 13b57cdd): intervalo 771fbbc3..13b57cdd; no domínio só `CHANGELOG.md` e os fragmentos `changelog.d/v049-copia-manifesto-por-fd.md`, `changelog.d/v049-g2-r11-lista-so-diminui.md` e `changelog.d/v050-retro-le-pedido-grande.md` apagados; `revalida: sim`. O 2ce2cff6..13b57cdd é um commit só (13b57cdd), com esses 4 arquivos (`git diff --stat`).
- A2 fechado: as 3 linhas novas da seção `## [0.50.4]` são o texto dos fragmentos letra a letra (`grep -xF` de cada linha `- ` do fragmento no 771fbbc3 contra a seção), as do #1630 e do #1634 em `### Alterado` e a do #1632 em `### Corrigido`, como os cabeçalhos dos fragmentos; nenhuma linha removida (`git diff 771fbbc3 13b57cdd -- CHANGELOG.md`). `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`, rc=0; `changelog.d/` só com o `README.md`. Versão segue 0.50.4.
- A `origin/develop` segue em 771fbbc3, ancestral do head: o merge deste PR deixa a seção fechada com a leva inteira até o #1634, e a tabela de regras afrouxadas abaixo, com #1630, #1632 e #1634, é a do PR `homolog` → `main`.
- A1 segue recomendado: pendência a registrar no corpo do PR de promoção; não bloqueia.
- Testes afetados: `python3 -m unittest tests.test_changelog`: OK (102 testes). A suíte fica com o CI do PR.

## Revalidação (head 771fbbc3, E3.13)
- Delta lido: `forge-check parecer delta docs/reviews/release-0.50.4.md` na branch melhoria/release-0.50.4-reval (cópia própria, head cdc6748a): intervalo 5f3869f6..cdc6748a, `delta: nenhum arquivo do domínio mudou`, `revalida: não`. A ferramenta tira "o que veio da base"; como esta branch nasce da `develop`, o delta real da leva fica fora dela. Lido à mão: `git log --first-parent 86eba826..771fbbc3` traz #1629 (a marca), #1630, #1632 e #1634, não só #1630 e #1634.
- Código de controle do delta (`git diff --stat 86eba826 771fbbc3`): `bin/forge-copia`, `bin/forge_erros.py` e `tests/catraca.py` (agora tocado: o escopo abaixo que diz "nenhuma mudança em `tests/catraca.py`" vale só até o 5f3869f6). Cada PR tem os pareceres próprios de review, QA e segurança no delta.
- #1630: a `regra_lista_so_diminui` entra em `_violacoes_das_regras`; lista ausente na base passa, qualquer outra forma reprova sem rótulo que a cale. Aperta.
- #1632: `abrir_regular` (O_NOFOLLOW, O_NONBLOCK e fstat de arquivo comum) e o `manifesto` por fd, pasta a pasta sem seguir link simbólico; os fds fecham no `finally`. Aperta.
- #1634: `teto_do_pedido()` dá 2 MB até 10/01/2027 (UTC, sem variável que adie) e volta a 1 MB sozinho; o aviso de 90% acompanha o teto. Afrouxamento real, rotulado, com a DECISÃO DO DONO 21/12 08:36 (O1) no corpo e vencimento no código (`R-DECISAO`).
- Marca: os 3 PRs deixam `changelog.d/v049-copia-manifesto-por-fd.md`, `changelog.d/v049-g2-r11-lista-so-diminui.md` e `changelog.d/v050-retro-le-pedido-grande.md` fora da seção `## [0.50.4]`. `bin/forge-changelog conferir-release` no 771fbbc3: rc=1 ("Há fragmentos em changelog.d/"). O `scripts/conferir-release.py --so-se-versao-mudou` do PR para a `homolog` (0.50.3 → 0.50.4) chama esse mesmo comando: promover o 771fbbc3, ou o merge deste PR, reprova no CI (A2). O commit da marca, 86eba826, não tem o #1634.
- Saída: `bin/forge-changelog release --anexar 0.50.4` sobre a `develop` (o `anexar_na_marca` do `forge-fechar` faz o mesmo), em PR próprio ou nesta branch, e revalidar o delta; depois, promover o commit que fecha a seção.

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
| #1630 | `tests/catraca.py` (`regra_lista_so_diminui`) | sim | não | aperta: a lista fechada dos pareceres só diminui, sem rótulo que cale |
| #1632 | `bin/forge-copia` (`manifesto`, `abrir_regular`) | não | não | aperta: leitura por fd, sem seguir link simbólico nem pendurar em FIFO |
| #1634 | `bin/forge_erros.py` (`teto_do_pedido`) | sim | sim | teto de leitura do pedido de 1 MB para 2 MB até 10/01/2027 (UTC), volta sozinho; DECISÃO DO DONO 21/12 08:36 (O1) |
| #1633 | `scripts/jarvis-forge` (`atualizar_base`), `bin/forge-testes` (mapa) | não | não | ação nova na abertura com falha aberta só para abrir a sessão; nenhuma guarda sai; o mapa ganha um teste (aperta) |

Afrouxamento real em #1603, #1606, #1615, #1621 e #1634, todos rotulados; #1602, #1613, #1614, #1622, #1625, #1630 e #1632 apertam; #1633 não afrouxa. O corpo do PR 1629 lista os 10 rotulados e deixa o afrouxamento real a este review: a tabela acima é a do PR `homolog` → `main`.

## Achados
- A1 (recomendado) bin/forge-fechar:1067 · O #1603 leva ao passo 7 a falha do cartão LIMPAR-E-GH-TOKEN-RECOMENDADOS (A2 da 0.50.3): o forge-copia limpar não confere a sujeira de novo no .lixo antes do rmtree (bin/forge-copia:720), e o git worktree remove sem --force, que saiu, a recusava. Ampliar o cartão ao fechar.

## Parecer
Aprovado no head 30d71c7e (revalidação do delta 13b57cdd..30d71c7e: merge da develop com o #1633 e o fragmento dele na seção da 0.50.4). O código do #1633 é o do head aprovado nos 3 pareceres dele e não afrouxa regra; o `conferir-release` sai rc=0. O A1 segue recomendado, como pendência no corpo do PR de promoção.

- ci: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8 verde
  run 50827338747 (CI, tentativa 2) no 30d71c7e: suíte 10/10, bateria (passos, python 3.14, verificações longas), instalação, mutação e teto de pulados em success; vermelhos só `bateria (pareceres)` e `bateria` (esperam os pareceres) e a `catraca` do run 50827338882 (o run 50827352394 da catraca passou). O head do PR andou para 3643d698, só `docs/security/`.
