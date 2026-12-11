---
tipo: review
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496
commit: b0f4d6788bb029ca854ded07a7502ba127269d91
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: release-0.49.6

Etapa E2.1: a leva inteira da 0.49.6 contra a `main` (`origin/main` ae6b35a5, base de merge 3266f643) até o head da branch da marca, b0f4d678 (PR #1395, aberto): os 20 itens mesclados na `develop` até o corte 34899e71, a marca 197317d1 e os três pareceres dela (50831c56, 92e02266, b0f4d678, só `docs/qa`, `docs/security` e `docs/reviews`). O `commit:` é o b0f4d678 que o brief pede no Entregar; a marca 197317d1 (o `Revisar-sha`) está nele e o diff entre os dois são só os três pareceres. Sem suíte nem mutação locais (brief; a suíte roda no CI, `R-REVIEW`).

- ci: b0f4d6788bb029ca854ded07a7502ba127269d91 verde

## CI
`gh pr checks 1395` no head b0f4d678: todos `pass` (suíte 10/10, `instalação`, `bateria (passos)`, `bateria (verificações longas)`, `teto de pulados`, `catraca (conferência)`), só os jobs de push na `develop` em `skipping`; runs 48673220056 (CI) e 48686814451 (Catraca), `headSha` b0f4d678, `completed success`. A marca 197317d1 também tem CI e Catraca verdes (runs 48666390246 e 48666389738). O corte 34899e71 tem o CI de push da `develop` verde (run 48664104040).

## Conferido na marca (197317d1)
- Manifestos: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.6; a `main` está em 0.49.5 (patch).
- `CHANGELOG.md`: `[Não publicado]` vazio (linha 5) e `## [0.49.6] - 2026-12-10` (linha 7); `changelog.d/` só com o `README.md`.
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "versão base: 0.49.5 | versão do PR: 0.49.6 / PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.5 | versão da release: 0.49.6", rc=0.
- A conferência fragmento a fragmento (20 linhas, sem perda nem duplicata) é a do parecer da marca (`docs/reviews/v049-release-0496.md`); não a refiz.

## Conferido na leva (origin/main..b0f4d678)
- Primeiro pai: 20 merges de PR, todos `MERGED` na `develop` (#1366, #1367, #1373, #1375, #1378 a #1393), mais a marca e os três pareceres dela, sem commit direto de código. #1374 e #1376 (pareceres da 0.49.5) já estão na `main`. A `main` não tem nada fora da base de merge (`git diff b0f4d678...origin/main` vazio).
- Pareceres na árvore: 63 arquivos novos em `docs/reviews`, `docs/qa` e `docs/security`; cada um dos 20 ramos tem review, QA e segurança com `parecer: aprovado`, e a marca tem os três. Nenhum item toca workflow, sem devops. Não refiz os reviews dos itens; vale o portão de cada um.
- Código fora de testes e docs (`git diff --stat origin/main b0f4d678`): `bin/forge-mutante` (+213 −50, #1366, #1380, #1385, #1391, #1392), `bin/forge-check` (+74), `bin/forge-testes` (+53), `hooks/_comum.py` (+33), `bin/forge-vigiar-ci` (+27), `hooks/salvar.py` (+13), `bin/forge-copia` (+11), `hooks/pesado.py` (+9), `scripts/abrir-pedido-release.py` (+9), `bin/forge-abrir-pr` (+7); 16 arquivos com os manifestos, o CHANGELOG e três docs de skill, +462 −93. Testes: 61 arquivos, +2826.
- Li os diffs dos três hooks, do `forge-copia`, do `forge-vigiar-ci`, do `forge-abrir-pr` e do `abrir-pedido-release.py`: o rearme do vigia (#1378) é único e limitado por `teto_do_prazo()` (`hooks/_comum.py:2905`), sem fonte externa (CPU dos filhos por `os.times`); o `pesado` (#1381) só deixa a rodada declarada por `--rodada` passar o filtro dos `pesados`; o `salvar` (#1388) aceita três pares chave=valor exatos (`hooks/salvar.py:35`), nenhum que rode código; o `forge-vigiar-ci` (#1387) sai `fim=conflito` antes do rollup e só dá verde com `MERGEABLE`, com teto de 10 leituras; o `forge-abrir-pr` (#1386) passa `--attr-source` da árvore vazia, como o `juncao_limpa` do `forge-check`. Os cinco PRs que tocam `bin/forge-mutante` entraram em série, cada um com o CI verde sobre a `develop` da vez, e o corte tem o CI de push verde.
- `git diff --check origin/main b0f4d678`: vazio.

## Regras afrouxadas
Os 5 PRs da leva com o rótulo `afrouxa-regra` (`gh pr view`, os mesmos do corpo do #1395), o controle tocado e o que cada um declara:

| PR | Item | Controle tocado | Regra | Declarado e decisão |
|---|---|---|---|---|
| #1366 | E1.1206, specs de pedidos diferentes numa rodada por pedido | `bin/forge-mutante` | R-CONFORMIDADE | **Afrouxa** (título): retira a recusa de specs de pedidos diferentes; dois testes protegidos renomeados para o comportamento novo; critério de reversão no PR; merge liberado pelo dono (DECISÃO DO DONO 2026-12-10 06:23, pedido v049). |
| #1367 | E1.1205, `pr` cobra no estrito o bloco de achados | `bin/forge-check`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real: aperta, o `cmd_pr` valida o parecer da branch no estrito; liberado na mesma decisão de 06:23. |
| #1378 | E1.1261, prazo vencido com o git trabalhando rearma | `hooks/_comum.py` | R-CONFORMIDADE | **Afrouxa o prazo, não a recusa**: com a CPU dos `git` filhos em pelo menos metade da parede, o vigia vai uma vez até o teto de 7,5 s em vez de 3 s; critério de reversão no PR (prazo vencido de 7,5 s em cópia nova, ou hook passando do `timeout` de 10 s). |
| #1382 | E1.1274, selo recusa desenho novo de cartão com desenho | `bin/forge-check`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real: o selo passa a recusar desenho duplicado; o dono confirmou a junção com o rótulo (DECISÃO DO DONO 2026-12-10 17:16). |
| #1390 | E1.1408, varrer aceita `core.hooksPath=.githooks` exato | `bin/forge-copia` | COPIA-VARRER-SECO (A7) | **Afrouxa**: a lista positiva da config local aceita `core.hookspath` só com um valor, o exato `.githooks`; todo git do varrer segue com `-c core.hooksPath=/dev/null`; o dono aceitou (DECISÃO DO DONO 2026-12-10 17:16). |

Dos cinco, afrouxam de fato #1366, #1378 e #1390; #1382 e #1390 têm o sim do dono no pedido v049, e #1366 e #1367 a liberação de 06:23. Sem o rótulo, o #1388 amplia a lista do `salvar` com três pares exatos e declara "sem afrouxamento real (catraca)": a catraca passou e o par não roda código. A marca não toca arquivo protegido.

## Achados
- A1 (recomendado) bin/forge-copia:87 · o #1390 afrouxa COPIA-VARRER-SECO (A7) e traz a medida, mas o corpo não tem critério de reversão escrito, ao contrário do #1366 e do #1378 (R-DECISAO). Cartão: acrescentar o critério no desenho PARECER-NEUTRALIDADE-NO-ENVIO, junto do PR 1b.

## Parecer
Aprovado no b0f4d678. A leva contra a `main` tem só os 20 PRs integrados na `develop`, cada um com review, QA e segurança aprovados, mais a marca com os três pareceres; os manifestos e o CHANGELOG batem em 0.49.6, as ferramentas da release dão rc=0 e o CI do head, da marca e do corte está verde. A tabela traz os cinco PRs com `afrouxa-regra`; afrouxam de fato #1366, #1378 e #1390, com a decisão do dono no pedido v049. O A1 é recomendado e vira cartão.
