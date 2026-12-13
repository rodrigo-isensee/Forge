---
tipo: review
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496b
commit: 4c2d09e76024e04de58cdf29183c6113e250407b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: release-0.49.6

Etapa E2.7: a leva da 0.49.6 refeita contra a `main` (`origin/main` ae6b35a5, base de merge 3266f643) no topo novo, a marca 4c2d09e7 do PR #1409 (o `Revisar-sha`), sobre a `develop` b985ef1c. Base: o parecer anterior da leva (E2.1, aprovado no b0f4d678, branch `melhoria/v049-release-0496`, mesclada pelo #1395 em da7ae52b); este parecer o substitui e confere só o delta, o que #1404, #1405 e #1409 trouxeram (`git diff da7ae52b 4c2d09e7`: 20 arquivos, +821 −8). Os 20 itens, a marca antiga e o conferido lá valem como estão. Sem suíte nem mutação locais (a suíte roda no CI, `R-REVIEW`).

- ci: 4c2d09e76024e04de58cdf29183c6113e250407b verde

## CI
Run 48846414853 (CI), `headSha` 4c2d09e7, `completed success`: suíte 10/10, `instalação (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `teto de pulados`, `bateria (pareceres)` e `bateria (suíte verde, falta parecer)` em `success`; só os jobs de push na `develop` em `skipped`. Catraca 48846414772 (`catraca (conferência)`, `catraca`) e Obsoletas 48846414753 em `success`. O head do PR já avançou para os pareceres de devops, QA e segurança (11c2afea, f59e3e36, e7bdbe5b, só `docs/devops`, `docs/qa` e `docs/security`); vale o CI do `Revisar-sha`.

## Conferido no delta
- Primeiro pai `da7ae52b..4c2d09e7`: só o merge do #1404 (e6738ce2), o do #1405 (b985ef1c) e a marca 4c2d09e7, sem commit direto. É o que a DECISÃO DO DONO de 2026-12-11 12:30 (v051) abre como exceção ao `R-FLUXO`: só os dois consertos do registro grande antes da promoção; nenhum outro item entrou.
- Os dois merges são o patch do PR, sem resolução de conflito: `git patch-id` do merge contra o 1.º pai igual ao da branch contra a base de merge (8b456efd no #1404, bc0d15fb no #1405).
- Pareceres dos itens: review, QA e segurança aprovados no a9fd9420 (#1404) e no ade50ef8 (#1405); do commit aprovado ao head de cada PR (9bfa5092, 50160243) o diff é só `docs/reviews`, `docs/qa` e `docs/security`. Não refiz os reviews dos itens; vale o portão de cada um.
- Código do delta: `bin/forge-check` +90 (o `cmd_arquivar_historico`, `bin/forge-check:9521`, e o subcomando), `bin/forge_erros.py` +12 −2 (lê `docs/pedidos/arquivo/*.md` com a chave do pedido de origem e o mesmo `TETO`), `bin/forge-testes` +2 −2 (mapa). Li o diff: o teto de 1000000 bytes não sobe (a decisão de 12:30); o arquivar recusa `--ate` fora da forma, pedido por caminho ou link, hook ilegível e arquivo acima do `TETO`, grava o arquivo com fsync antes de regravar o pedido sob a trava, e as linhas de `LINHA_PROTEGIDA` ficam no pedido. O M52 de `tests/mutantes/v048-forge-erros-8.json` acompanha a troca de `arq.stem` por `pedido`.
- Marca 4c2d09e7: `CHANGELOG.md` ganha as duas linhas na `[0.49.6]` (uma em Adicionado, uma em Alterado), com o texto igual ao dos fragmentos `changelog.d/v051-arquivar-historico.md` e `changelog.d/v051-erros-le-arquivados.md`, que ela apaga; `[Não publicado]` segue vazio e `changelog.d/` só com o `README.md`. Manifestos em 0.49.6 (`.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`), `main` em 0.49.5.
- Ferramentas no 4c2d09e7: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "versão base: 0.49.5 | versão do PR: 0.49.6", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.5 | versão da release: 0.49.6", rc=0; `git diff --check origin/main 4c2d09e7` vazio. Leva inteira contra a `main`: 161 arquivos, +6582 −208.

## Regras afrouxadas
Os PRs da leva com o rótulo `afrouxa-regra` e o `forge-check afrouxamentos --prs 1366,1367,1378,1382,1390,1404,1405` (ref b985ef1): "real=2 so-protegido=4 sem-violacao=1".

| PR | Item | Controle tocado | Ferramenta | Declarado e decisão |
|---|---|---|---|---|
| #1366 | v049 E1.1206, specs de pedidos diferentes numa rodada por pedido | `bin/forge-mutante` | real, R-CONFORMIDADE | **Afrouxa**: retira a recusa de specs de pedidos diferentes; critério de reversão no PR; liberado pelo dono (DECISÃO DO DONO 2026-12-10 06:23, v049). |
| #1378 | v049 E1.1261, prazo vencido com o git trabalhando rearma | `hooks/_comum.py` | so-protegido | **Afrouxa o prazo, não a recusa**: rearme único até o teto de 7,5 s com a CPU dos `git` filhos em pelo menos metade da parede; critério de reversão no PR. |
| #1390 | v049 E1.1408, varrer aceita `core.hooksPath=.githooks` exato | `bin/forge-copia` | real, R-QA | **Afrouxa** COPIA-VARRER-SECO (A7): aceita só o valor exato `.githooks`; todo git do varrer segue com `core.hooksPath=/dev/null`; dono aceitou (DECISÃO DO DONO 2026-12-10 17:16, v049); sem critério de reversão (A1). |
| #1405 | v051 E2.2, `forge-check arquivar-historico` | `bin/forge-check` | so-protegido | **Sem afrouxamento real**: só acrescenta um subcomando; o rótulo é o que a catraca pede por tocar `bin/forge-check`, posto depois das três revisões (DECISÃO DO DONO 2026-12-11 12:58 e 13:00, v051); critério de reversão no PR; o teto não muda. |

Também rotulados, sem afrouxamento real (ferramenta: so-protegido): #1367 e #1382, os dois apertam (detalhe no parecer anterior). O #1404 não tem rótulo (ferramenta: sem-violacao). Afrouxam de fato #1366, #1378 e #1390, todos com a decisão do dono no pedido v049; a marca não toca arquivo protegido.

## Achados
- A1 (recomendado) bin/forge-copia:87 · do parecer anterior, segue aberto: o #1390 afrouxa COPIA-VARRER-SECO (A7) com a medida, mas sem critério de reversão escrito, ao contrário do #1366, do #1378 e do #1405 (R-DECISAO). Cartão: o critério no desenho PARECER-NEUTRALIDADE-NO-ENVIO.

## Parecer
Aprovado no 4c2d09e7. O delta sobre a leva já aprovada são só os dois consertos do registro grande que a exceção do dono de 2026-12-11 12:30 deixou entrar (#1404 e #1405, cada um com review, QA e segurança aprovados, mesclados sem conflito) e a marca nova, que junta os dois fragmentos na `[0.49.6]` sem perda; o teto de leitura não sobe, as ferramentas da release dão rc=0 e o CI do `Revisar-sha` está verde. A tabela traz #1366, #1378, #1390 e #1405; afrouxam de fato os três da v049, o #1405 só leva o rótulo da catraca. O A1 é recomendado e vira cartão.
