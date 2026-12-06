---
tipo: review
contrato: 1
pedido: release-0.49.1
branch: melhoria/v049-marca-0491
commit: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: release-0.49.1

Etapa E2.1: a marca da 0.49.1 (PR #1271, head 2237d0f5) e a leva inteira contra a `main` (`origin/main` 42859c40 até o head, 222 commits), num parecer só. Sem suíte local (roda no CI, `R-REVIEW`) e sem mutação local (fica no CI); rodei só o teste da marca.

- ci: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45 verde

## Conferido na marca
- Manifestos: `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3` em 0.49.1; a `main` está em 0.49.0 (patch). O `marketplace.json` não tem campo de versão.
- CHANGELOG: `[Não publicado]` vazio (`CHANGELOG.md:5`), seção `[0.49.1] - 2026-12-05` (`CHANGELOG.md:7`) com 23 linhas `- `, acima de `[0.49.0]` (`CHANGELOG.md:34`). As linhas dos 23 fragmentos de `changelog.d/` em `origin/develop` b190a739 estão todas na seção (`grep -qxF`, falta=0), e o diff do `CHANGELOG.md` contra a `develop` não apaga nenhuma linha.
- `changelog.d/` só com o `README.md`; o diff contra a `develop` são os 2 manifestos, o `CHANGELOG.md` e os 23 fragmentos apagados (26 arquivos); `origin/develop` é ancestral do head.
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/develop`: "PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.0 | versão da release: 0.49.1", rc=0; `git diff --check origin/main HEAD`: limpo.
- Teste da marca: `python3 -m unittest tests.test_changelog` com ambiente limpo e `FORGE_SUITE_PROCS=1`: 102 testes, OK. O resto do `--listar` (45 módulos) vale pelo CI do head.
- Commits da marca: 3275957f (E1.1), o merge da `develop` 5ff8e45d e 2237d0f5 (E1.2, `--anexar` dos PRs 1269, 1219 e 1255), Conventional Commits em português, sem arquivo protegido (`R-FLUXO`, `R-VERIFY`). O `teto: excedido` do corpo do PR vale para a marca, que não tem código próprio.

## Conferido na leva (origin/main..head)
- 23 PRs, todos `MERGED` na `develop`: 20 na primeira linha da `develop` até o corte 4317390a e 3 (#1269, #1219, #1255) trazidos pelo merge 5ff8e45d. Nenhum commit direto fora de PR na primeira linha.
- Cada PR tem os três pareceres (review, QA e segurança) na árvore do head: 69 arquivos, todos `parecer: aprovado`, lidos no frontmatter. Não refiz os reviews dos itens; vale o portão de cada um.
- A lista de PRs da tabela do corpo do #1271 bate com as linhas da seção 0.49.1 e com os merges da leva.

## Regras afrouxadas
Os 12 PRs com o rótulo `afrouxa-regra` (`gh pr view`), o arquivo de controle que a catraca cobrou e o motivo dado no PR:

| PR | Item | Controle tocado | Regra | Motivo no PR |
|---|---|---|---|---|
| #1209 | E1.363, três pareceres fora da promoção | `bin/forge-check`, `bin/forge-testes`, corpus `tests/hooks/parecer/` | R-CONFORMIDADE, teto do corpus dos hooks | Decisão do dono de 05/12 10:34 (v049, 1a): teto do corpus sobe para 6816 subprocessos e até +6,7% de passos; a medida ficou em 7150166, abaixo do autorizado. |
| #1218 | E1.447, saída 3 do dirigido no pre-push | `.githooks/pre-push` (trecho do dono) | R-CONFORMIDADE | Sem afrouxamento real: a saída 3 segue barrando o envio e não grava prova; o rótulo vem só pelo arquivo protegido. |
| #1220 | E1.449, registro do prazo vencido | `hooks/_comum.py` (trecho do dono) | R-CONFORMIDADE | Sem afrouxamento real: só testes e campos a mais no registro. |
| #1259 | E1.567, guarda do protegido em tests/ | `tests/catraca.py` | R-CONFORMIDADE | Aperta: guarda nova em `tests/catraca.py` ou `tests/neutralidade.py` sem mutante passa a reprovar com R-QA. |
| #1262 | E1.568, conferida com só pareceres depois do código | `bin/forge-check` | R-CONFORMIDADE | Sem afrouxamento real declarado; o rótulo vem pela mudança em `bin/forge-check`. |
| #1263 | E1.589, pr-texto e o rótulo declarado | `tests/catraca.py` | R-CONFORMIDADE | Aperta: a conferência só soma violação (corpo sem afrouxamento com arquivo protegido e sem rótulo reprova). |
| #1265 | E1.591, clone com gc.auto 0 | `bin/forge-copia`, `bin/forge-testes` | R-CONFORMIDADE | O PR não traz a linha `Rótulo:`; a mudança é de configuração do clone, sem regra afrouxada; o rótulo vem pelo arquivo protegido. |
| #1267 | E1.632, portão conta do Revisar-sha | `bin/forge-check` | R-CONFORMIDADE | Decisão do dono de 05/12 19:59: exceção à regra de uma mudança por arquivo em `bin/forge-check` para consertar a conferência. |
| #1256 | E1.546, recusa do conformidade cita o trecho | `hooks/conformidade.py`, `hooks/_comum.py`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real: só testes do time; o trecho de hooks/ é do dono. |
| #1253 | E1.539, plugin validate na versão do time | `.github/workflows/ci.yml` | R-CONFORMIDADE | Afrouxamento real: o `claude plugin validate --strict` do CI aceita o aviso de bin/, e só ele, que aparece no log e como anotação; pedido ao dono. |
| #1264 | E1.592, folga do cgroup sem o slab recuperável | `bin/forge-testes`, `bin/forge_apoio_testes.py` | R-TETO | Afrouxamento real declarado no título: a folga sobe quando o cache e o slab recuperável são grandes; decisão do dono de 05/12 13:34, P2 (a). |
| #1255 | E1.545, selar confere PR e caminhos | `bin/forge-check` | R-CONFORMIDADE | Sem afrouxamento real: só acrescenta reprovação ao selo. |

Dos 12, dois afrouxam de fato (#1253 e #1264), ambos com o motivo e a autorização no PR; dois apertam (#1259, #1263); os outros oito pedem o rótulo só por tocar arquivo de controle. A marca em si não toca arquivo protegido.

## Achados
- A1 (recomendado) docs/reviews/release-0.49.1.md:41 · O PR #1265 levou o rótulo afrouxa-regra sem a linha `Rótulo:` do modelo no corpo; o motivo só se lê pelo arquivo tocado. Cartão: a catraca pr-texto cobrar a linha quando o rótulo está no PR.
- A2 (recomendado) CHANGELOG.md:7 · `forge-check pr release-0.49.1 --previo --base main` conta 580 linhas de código na leva; o corpo do #1271 diz `teto: excedido, 430 linhas`. O PR homolog → main (E3.1) deve trazer `teto: excedido, 580 linhas, <motivo>`.

## Parecer
Aprovado no head 2237d0f5. A marca junta os 23 fragmentos sem perda nem acréscimo, os dois manifestos batem com a seção do CHANGELOG, e a leva contra a `main` tem só PRs integrados com os três pareceres aprovados. A tabela acima traz o motivo de cada uma das 12 regras afrouxadas para o PR homolog → main (E3.1). O A1 é recomendado e vira cartão depois do merge.
