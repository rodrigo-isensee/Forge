---
tipo: review
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: c8f1c8a9142cee9106076055c75e647289397a67
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: release-0.48.5, marca da 0.48.5 e leva contra a main (E2.1)

Esta é a primeira rodada, no head 0eca60a5 do PR #1091. Trabalhei numa cópia de revisão própria (`~/.forge-contrib/wt/v048-marca-0485-tech-lead-3`). O código da marca vai até 0b152119, que é o `Revisar-sha` do brief. De 0b152119 a 0eca60a5 só entram os três pareceres da marca no pedido v048 (`docs/reviews/`, `docs/qa/` e `docs/security/v048-marca-0485.md`). Revisei a marca, que é o diff `origin/develop...0b152119` com merge-base 89723c6b, e a leva `origin/main..0eca60a5`: 21 PRs desde a marca da 0.48.4 e a própria marca. A leva soma 178 arquivos, com 7.294 inserções e 452 remoções.

## CI
- ci: c8f1c8a9142cee9106076055c75e647289397a67 verde

Na revalidação E2.13, o run CI 46609614508 e o run Catraca 46611035878 rodaram no head c8f1c8a9 do PR #1091 e deram `pass`, com a suíte 1/10 a 10/10, a bateria, a instalação de ponta a ponta (python 3.14), o teto de pulados e a catraca. O único check pendente é `bateria (espera parecer)`, que espera os pareceres. Na revalidação (E2.9), os runs CI 46594907465 e Catraca 46596562148 rodaram com headSha 8a78d8d0 e deram `success`, incluindo a suíte 1/5 a 5/5 e a instalação de ponta a ponta. O único check pendente é `bateria (espera parecer)`, que espera os pareceres. Na 1.ª rodada, os runs CI 46585578169 e Catraca 46587559465 rodaram com headSha 0eca60a5 e deram `success`. Passaram a suíte 1/5 a 5/5, a bateria (passos, verificações longas, python 3.14, pareceres), a instalação de ponta a ponta (python 3.14), o teto de pulados, a árvore já provada na develop e a catraca (conferência). O único check pendente é `espera em andamento (Catraca)`, o job que vigia a catraca, que não testa nada. Não rerrodei a suíte.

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
Cruzei `gh pr list --label afrouxa-regra` com os 21 merges da leva. Na 1.ª rodada eram 8 PRs; com a revalidação E2.13 são 10, os mesmos dez do corpo do #1091. Nos eventos `labeled` de cada PR, o rótulo foi aplicado pelo login do dono do repositório, nas datas abaixo (UTC). Na coluna "Título", "sim" quer dizer que o título traz `[afrouxa-regra: ...]`.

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
| #1085 | 0.48.5 | CI: suíte de 5 para 10 partes (`.github/workflows/ci.yml`, arquivo protegido; sem afrouxamento real) | 01/12 08:04 | não |
| #1092 | 0.48.5 | `forge-check anotar --tipo pergunta` recusa a já respondida (controle `cmd_anotar`, só aperta) | 01/12 07:35 | sim |

A marca #1091 não afrouxa nada.

## Revalidação pelo delta (E2.9)
Li só `forge-check parecer delta docs/reviews/release-0-48-5.md`, no intervalo 0b152119..8a78d8d0 e sem o que veio da develop. No domínio do parecer, só o `CHANGELOG.md` muda. A seção 0.48.5 ganha 4 linhas, uma para cada fragmento de #1087, #1088, #1089 e #1090, e não perde nenhuma. Os quatro PRs foram revisados um a um e estão `MERGED` na develop, sem o rótulo `afrouxa-regra`. Contra 0b152119, `docs/regras/` não muda e `tests/config.json` só ganha 4 invariantes, sem tirar nenhum. A seção 0.48.5 passa a ter 26 entradas. `changelog.d/` fica só com o `README.md`, e `bin/forge-changelog conferir-release` dá `ok`. O A1 da 1.ª rodada está resolvido: os três PRs agora entram na 0.48.5. A tabela de regras afrouxadas não muda e continua com 8 PRs.

## Revalidação pelo delta (E2.13)
Li só `forge-check parecer delta docs/reviews/release-0-48-5.md`, no intervalo 8a78d8d0..c8f1c8a9 e sem o que veio da develop (base 917bb31f). No domínio do parecer, só o `CHANGELOG.md` muda: a seção 0.48.5 ganha 4 linhas, uma para cada fragmento de #1067, #1085, #1092 e #1093, e não perde nenhuma; passa a 30 entradas, como diz o corpo do PR. `changelog.d/` fica só com o `README.md`, e `bin/forge-changelog conferir-release` dá `ok`. Os quatro PRs estão `MERGED` na develop e foram revisados um a um. O #1085 e o #1092 têm o rótulo `afrouxa-regra`, aplicado pelo login do dono (08:04 e 07:35 UTC de 01/12); #1067 e #1093 não. Contra 8a78d8d0, `tests/config.json` só ganha o invariante "a que muda regra vira PR na hora" (R-DECISAO, #1093), sem tirar nenhum. `gh pr list --label afrouxa-regra --state merged` dá, de #1060 em diante, exatamente os 10 PRs da tabela acima, e a seção "Regras afrouxadas" do corpo do PR #1091 lista os mesmos 10.

## Achados
- A2 (recomendado) .claude/CLAUDE.md:15 · Dos 10 PRs com o rótulo afrouxa-regra, 7 (#1060, #1063, #1070, #1071, #1072, #1076, #1085) não trazem o destaque no título que o CLAUDE.md pede. É a mesma classe do A2 da release-0.48.4. Leve ao PR da main a tabela acima, com a coluna Título.
- A3 (recomendado) docs/regras/R-DECISAO.md:14 · O #1084 (Dono acima do projeto) e o #1074 (R-REVIEW:14, aprovado segue sozinho) mudam o texto de regras com ID sem o rótulo afrouxa-regra. Os invariantes só crescem e a segurança aprovou. Cite os dois no PR da main, fora da tabela.

## Parecer
Aprovado. As duas versões batem, e os 21 fragmentos foram juntados ao CHANGELOG (22 entradas) sem perda e apagados. A leva contra a main tem os 21 itens esperados, cada um com os três pareceres aprovados. A lista de regras afrouxadas confere com os rótulos aplicados pelo dono. O CI do head 0eca60a5 está verde, com a instalação de ponta a ponta incluída. Na revalidação, a 0.48.5 recebe os quatro PRs que estavam na develop (26 entradas), sem nenhuma regra afrouxada nova, e o CI de 8a78d8d0 está verde. Na revalidação E2.13, a 0.48.5 recebe #1067, #1085, #1092 e #1093 (30 entradas); a tabela de regras afrouxadas passa a 10 PRs, igual ao corpo do PR, e o CI de c8f1c8a9 está verde. Os dois achados restantes são recomendados e não bloqueiam a promoção (`R-REVIEW`).
