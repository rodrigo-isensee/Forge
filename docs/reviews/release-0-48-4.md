---
tipo: review
contrato: 1
pedido: release-0.48.4
branch: melhoria/marca-0.48.4
commit: 4ba27e65bf5398069e46a346a48df7cb4ac61a00
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: release-0.48.4, marca da 0.48.4 e leva contra a main (E2.1)

Primeira rodada no head 4ba27e65 do PR #1062, em cópia de revisão própria (`~/.forge-contrib/wt/rev-0484`, clone limpo no head, com `+refs/pull/*/head:refs/remotes/origin/pr/*`). Revisei a marca, que é o diff `1342718f..4ba27e65`, e a leva `origin/main..4ba27e65`: 35 PRs na `develop` desde a marca da 0.48.2 (#1023) e a própria marca. No total são 276 arquivos, com 10.872 inserções e 475 remoções.

## CI
- ci: 4ba27e65bf5398069e46a346a48df7cb4ac61a00 verde

Os runs CI 46483730560 e Catraca 46483930997 rodaram no headSha 4ba27e65 e deram `success`. Passaram a suíte 1/5 a 5/5, a bateria (passos, verificações longas, python 3.14), a instalação de ponta a ponta (python 3.14), o teto de pulados, a árvore já provada e a catraca (conferência). `gh pr checks 1062` deu rc=0. O CI de push da `develop` em 1342718f também deu `success`. Não rerrodei a suíte.

## Marca
- **Versão:** `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.3 para 0.48.4, uma subida de patch da série de releases. A main está em 0.48.2. O CHANGELOG abre `## [0.48.4] - 2026-11-30` sobre `## [0.48.3]` e `## [0.48.2]`, e o diff do CHANGELOG contra a main não remove linha nenhuma.
- **Fragmentos:** os 10 `changelog.d/v048-*.md` apagados (9 da E1.1 e o do #1059, anexado na E1.2) têm cada linha `- ` presente no CHANGELOG, conferida com `grep -xF`. A seção 0.48.4 tem 10 itens, nada a mais. `bin/forge-changelog conferir-release` dá `ok: changelog.d/ sem fragmentos pendentes`.
- **Diff da marca:** são 13 arquivos (2 manifestos, CHANGELOG e 10 fragmentos), sem código. O corpo do PR bate com o diff.

## Leva contra a main
- **PRs:** `git log --first-parent --merges origin/main..1342718f` dá 35 merges. São os 23 da 0.48.3 e a marca #1046, que o `docs/reviews/v048-release-0-48-3.md` já conferiu, mais os 11 da tabela do corpo do PR #1062 (#1047 a #1059). Não falta nem sobra item. Os 35 estão `MERGED` na `develop`, sem check vermelho no `statusCheckRollup`.
- **Pareceres por item:** todos os itens de código da 0.48.4 têm review, QA e segurança aprovados gravados no PR, exceto o #1050, que entrou sem o parecer de QA (ver A1). O #1048 carrega os pareceres da marca #1046. O #1038 é só de docs.
- **Regras e invariantes:** contra a main, `tests/config.json` só acrescenta invariantes. Os arquivos de `docs/regras/` tocados são R-SEGURANCA (#1020), R-TETO (#1040) e R-BRIEF (#1047). O #1047 só acrescenta o procedimento da citação pelo lugar e os invariantes dele, sem afrouxar, e por isso fica fora da tabela.

## Regras afrouxadas desde a 0.48.2 (para o PR homolog → main)
Conferi com `gh pr list --label afrouxa-regra` cruzado com os 35 merges da leva. São exatamente 12 PRs, os mesmos do corpo do #1062. Nos eventos `labeled` de cada PR, o rótulo foi aplicado pelo login do dono do repositório, nas datas abaixo (UTC). Na coluna "Título", "sim" quer dizer que o título traz `[afrouxa-regra: ...]`.

| PR | Versão | Regra / alcance | Rótulo (UTC) | Título |
|---|---|---|---|---|
| #1011 | 0.48.3 | HOOK-PROPRIA-COPIA (aperta o controle) | 29/11 18:02 | sim |
| #1015 | 0.48.3 | `ci.yml` reaproveita a suíte da mesma árvore | 29/11 23:27 | sim |
| #1020 | 0.48.3 | R-SEGURANCA (decisão do dono 28/11 11:47, C) | 29/11 19:01 | sim |
| #1031 | 0.48.3 | R-REVIEW: espera de revisão fica amarela | 29/11 21:32 | sim |
| #1032 | 0.48.3 | escopo da entrega: spec -N, fragmento da marca, caso declarado (defeito) | 30/11 00:04 | sim |
| #1036 | 0.48.3 | R-CONFORMIDADE: leitura com variável libera, escrita segue recusada | 30/11 00:04 | sim |
| #1039 | 0.48.3 | pre-push do modelo (arquivo de controle), sem afrouxamento real | 30/11 01:15 | não |
| #1040 | 0.48.3 | R-TETO, parte pesado (decisão do dono 29/11, 1b) | 30/11 01:32 | sim |
| #1041 | 0.48.3 | job `espera-amarela` com `statuses: write`, sem afrouxamento real | 30/11 09:17 | não |
| #1048 | 0.48.4 | `bin/forge-check` citado no corpo; diff final só de pareceres | 30/11 11:11 | não |
| #1054 | 0.48.4 | BRIEF-SONDA-ESCRITA-FALSA: o selo tira da escrita só a cópia fiel | 30/11 14:11 | sim |
| #1057 | 0.48.4 | `tests/catraca.py` (ADR 0008), aperta: três pareceres em todo PR | 30/11 15:25 | não |

A marca #1062 não afrouxa nada.

## Achados
- A1 (recomendado) CHANGELOG.md:20 · O #1050 (bin/forge-testes, classe C) entrou na develop sem parecer de QA gravado: o QA E14.720 aprovou no 30a42c67 sem achados, mas o merge do dono veio antes da gravação (pedido v048, linhas 280, 281 e 1992). O corpo do PR da main deve citar o fato.
- A2 (recomendado) .claude/CLAUDE.md:15 · Dos 12 PRs com o rótulo afrouxa-regra, 4 (#1039, #1041, #1048, #1057) não trazem o destaque no título que o CLAUDE.md pede. Os 4 se declaram sem afrouxamento real ou como aperto. Leve ao PR da main a tabela acima, com a coluna Título.

## Parecer
Aprovado. As duas versões batem, e os 10 fragmentos foram juntados ao CHANGELOG sem perda e apagados. A leva contra a main tem os 35 itens esperados, todos com CI verde, e a lista de regras afrouxadas confere com os rótulos do dono. O CI do head 4ba27e65 está verde, com a instalação de ponta a ponta incluída. Os dois achados são recomendados e não bloqueiam a promoção (`R-REVIEW`). O A1 registra um portão já passado por decisão do dono, e a fala dele está no pedido v048, linha 281. O A2 trata da forma do título, e o rótulo do dono já está em todos os 12 PRs.
