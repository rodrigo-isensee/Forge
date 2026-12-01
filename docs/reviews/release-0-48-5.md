---
tipo: review
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: 0b1521197f3a4ffbb50c1a161cf6a0b1cc19f516
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: release-0.48.5, marca da 0.48.5 e leva contra a main (E2.1)

Esta é a primeira rodada, no head 0eca60a5 do PR #1091. Trabalhei numa cópia de revisão própria (`~/.forge-contrib/wt/v048-marca-0485-tech-lead-3`). O código da marca vai até 0b152119, que é o `Revisar-sha` do brief. De 0b152119 a 0eca60a5 só entram os três pareceres da marca no pedido v048 (`docs/reviews/`, `docs/qa/` e `docs/security/v048-marca-0485.md`). Revisei a marca, que é o diff `origin/develop...0b152119` com merge-base 89723c6b, e a leva `origin/main..0eca60a5`: 21 PRs desde a marca da 0.48.4 e a própria marca. A leva soma 178 arquivos, com 7.294 inserções e 452 remoções.

## CI
- ci: 0b1521197f3a4ffbb50c1a161cf6a0b1cc19f516 verde

Os runs CI 46585578169 e Catraca 46587559465 rodaram com headSha 0eca60a5 e deram `success`. Passaram a suíte 1/5 a 5/5, a bateria (passos, verificações longas, python 3.14, pareceres), a instalação de ponta a ponta (python 3.14), o teto de pulados, a árvore já provada na develop e a catraca (conferência). O único check pendente é `espera em andamento (Catraca)`, o job que vigia a catraca, que não testa nada. Não rerrodei a suíte.

## Marca
- **Versão:** `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.4 para 0.48.5, uma subida de patch da série de releases. A main está em 0.48.4. O CHANGELOG abre `## [0.48.5] - 2026-12-01` sobre `## [0.48.4]`, e o diff do CHANGELOG contra a main não remove linha nenhuma.
- **Fragmentos:** a marca apaga 21 fragmentos (20 do corte e o do #1082, que entrou por `release --anexar 0.48.5`). A seção 0.48.5 tem 22 entradas, porque o `v048-entrega-prova-do-pr-certo.md` traz duas. Contra a main, `changelog.d/` fica só com o `README.md`. `bin/forge-changelog conferir-release` dá `ok: changelog.d/ sem fragmentos pendentes`.
- **Diff da marca:** são 24 arquivos (os 2 manifestos, o CHANGELOG e os 21 fragmentos), sem código. O corpo do PR bate com o diff, e o texto do "Como medir" já fala em 22 entradas (era o A2 do parecer da marca no v048).

## Leva contra a main
- **PRs:** `git log --first-parent --merges origin/main..0eca60a5` dá os merges de #1060 a #1086. O #1082 entra pelo merge da develop dc7fb702. São exatamente os 21 itens da tabela do corpo do PR #1091, e não falta nem sobra item. Os 21 estão `MERGED` na `develop`.
- **Pareceres por item:** procurei por `branch: melhoria/<branch>` em `docs/reviews/`, `docs/qa/` e `docs/security/`. Cada um dos 21 itens tem review, QA e segurança gravados, todos `aprovado`.
- **Regras e invariantes:** contra a main, `tests/config.json` só acrescenta 4 invariantes, sem tirar nenhum. Os arquivos de `docs/regras/` tocados são dois.
  - R-REVIEW (#1074): acrescenta "aprovado segue sozinho para a junção" e "o cartão vai às ideias". O resto é só redação, e as citações AQ-5 e G1.2 saíram do texto.
  - R-DECISAO (#1084): acrescenta "Dono acima do projeto" e compacta a redação. A "Decisão óbvia" foi para `skills/falar-com-o-dono/pergunta-pendente.md:9`, e a segurança registra que o controle dela é a ferramenta (`docs/security/v048-decisao-dono-acima-regra-projeto.md`).
  - Nenhum dos dois tem o rótulo `afrouxa-regra`. Os dois declaram no título `[invariante: ... ganha 2 trechos, nenhum sai]`.

## Regras afrouxadas desde a 0.48.4 (para o PR homolog → main)
Cruzei `gh pr list --label afrouxa-regra` com os 21 merges da leva. São exatamente 8 PRs, os mesmos do corpo do #1091. Nos eventos `labeled` de cada PR, o rótulo foi aplicado pelo login do dono do repositório, nas datas abaixo (UTC). Na coluna "Título", "sim" quer dizer que o título traz `[afrouxa-regra: ...]`.

| PR | Versão | Regra / alcance | Rótulo (UTC) | Título |
|---|---|---|---|---|
| #1060 | 0.48.5 | catraca na promoção: falha da API dá vermelho, não espera (aperta) | 30/11 17:13 | não |
| #1063 | 0.48.5 | `forge-check entrega`: prova de mutação e de pronto do PR e do head certos (aperta) | 30/11 19:30 | não |
| #1070 | 0.48.5 | `forge-testes --listar`: diff de workflow lista só os testes que o leem | 30/11 22:23 | não |
| #1071 | 0.48.5 | hook conformidade: política validada pelo `map`, mesmas decisões no corpus | 30/11 22:31 | não |
| #1072 | 0.48.5 | CI: push na develop reaproveita a bateria do PR pelo selo da árvore | 01/12 01:07 | não |
| #1076 | 0.48.5 | entrega: `bateria (espera parecer)` fora da conferência pelo CI; o merge segue exigindo tudo | 01/12 01:35 | não |
| #1082 | 0.48.5 | `test_hooks_json` admite o recibo no Stop; ordens avisa sem cortar (ordem do dono 30/11) | 01/12 05:16 | sim |
| #1086 | 0.48.5 | entrega ignora `catraca (espera rótulo)`; teste da volta renomeado (controle `bin/forge-check`) | 01/12 04:14 | sim |

A marca #1091 não afrouxa nada.

## Achados
- A1 (recomendado) CHANGELOG.md:7 · Os PRs #1088, #1087 e #1090 entraram na develop depois do head e ficam fora da 0.48.5, ao contrário do que o "Riscos" do #1091 promete (anexar). Nenhum tem afrouxa-regra. Promova à homolog o commit da marca e registre no PR da main que eles vão à 0.48.6.
- A2 (recomendado) .claude/CLAUDE.md:15 · Dos 8 PRs com o rótulo afrouxa-regra, 6 (#1060, #1063, #1070, #1071, #1072, #1076) não trazem o destaque no título que o CLAUDE.md pede. É a mesma classe do A2 da release-0.48.4. Leve ao PR da main a tabela acima, com a coluna Título.
- A3 (recomendado) docs/regras/R-DECISAO.md:14 · O #1084 (Dono acima do projeto) e o #1074 (R-REVIEW:14, aprovado segue sozinho) mudam o texto de regras com ID sem o rótulo afrouxa-regra. Os invariantes só crescem e a segurança aprovou. Cite os dois no PR da main, fora da tabela.

## Parecer
Aprovado. As duas versões batem, e os 21 fragmentos foram juntados ao CHANGELOG (22 entradas) sem perda e apagados. A leva contra a main tem os 21 itens esperados, cada um com os três pareceres aprovados. A lista de regras afrouxadas confere com os rótulos aplicados pelo dono. O CI do head 0eca60a5 está verde, com a instalação de ponta a ponta incluída. Os três achados são recomendados e não bloqueiam a promoção (`R-REVIEW`).
