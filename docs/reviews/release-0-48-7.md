---
tipo: review
contrato: 1
pedido: release-0.48.7
branch: melhoria/v048-marca-0487
commit: e12b14d321a65373bee9eb2cd2afe2487a5c7087
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: release-0.48.7, marca da 0.48.7 e leva contra a main (E2.1)

1.ª rodada, no `Revisar-sha` e12b14d3 do PR #1144 (a marca), numa cópia de revisão própria (`~/.forge-contrib/wt/v048-marca-0487-tech-lead-3`, criada pelo `forge-copia clone --revisao`). O head do PR é 2d5c783e: sobre a marca vêm só os três pareceres da marca (`docs/reviews/`, `docs/qa/`, `docs/security/v048-marca-0487.md`). Revisei a marca (`2647062b..e12b14d3`, um commit) e a leva `origin/main..e12b14d3`: 23 PRs mesclados na `develop` desde a v0.48.6 e a própria marca. A leva soma 202 arquivos, com 10.639 inserções e 403 remoções.

## CI
- ci: e12b14d321a65373bee9eb2cd2afe2487a5c7087 verde

`gh run list --commit e12b14d3`: CI 46964429345, Catraca 46964429243 e Obsoletas 46964429276, todos `completed/success`. No head 2d5c783e, `gh pr checks 1144` dá rc 0: o run CI 46968283199 (headSha 2d5c783e conferido) e a Catraca 46968283471 dão `pass` na suíte 1/10 a 10/10 (python 3.12), na bateria (passos, verificações longas, python 3.14, pareceres), na instalação de ponta a ponta (python 3.14), no teto de pulados, na árvore já provada na develop, na catraca e na catraca (conferência). Os jobs do push na develop e a cobertura informativa aparecem `skipping`, como num PR. Não rerrodei a suíte. À mão rodei só `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`.

## Marca
- **Versão:** `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.6 para 0.48.7, patch da série de releases. A main está em 0.48.6. O `CHANGELOG.md` abre `## [0.48.7] - 2026-12-02` abaixo de `## [Não publicado]` e acima da 0.48.6, só com inserções (32 linhas, nenhuma removida contra a main).
- **Fragmentos:** a marca apaga 23 fragmentos, um por PR da leva; contra a main, `changelog.d/` fica só com o `README.md`. A seção 0.48.7 tem 27 entradas em Adicionado, Alterado e Corrigido (alguns fragmentos trazem mais de uma linha); o parecer da marca (`docs/reviews/v048-marca-0487.md`) conferiu linha a linha, e eu não repito.
- **Diff da marca:** 26 arquivos (os 2 manifestos, o CHANGELOG e os 23 fragmentos), sem código. O corpo do PR explica os 23 itens contra os "21 itens" da DECISÃO DO DONO de 2026-12-02 18:20: 21 no corte (04f701b9), mais o #1136 e o #1141, que entraram antes da retomada.
- **Rascunho:** o PR #1144 está pronto (`isDraft: false`), não em rascunho: a ordem do dono o mantinha em rascunho até as três revisões da marca, que já estão no head.

## Leva contra a main
- **PRs:** `git log --first-parent origin/main..e12b14d3` mostra 23 merges, de #1121 a #1141, e a marca. São exatamente os 23 itens da tabela do corpo do #1144, sem item faltando nem sobrando, e os 23 estão `MERGED` na `develop`.
- **Pareceres por item:** procurei por `branch: melhoria/v048-<slug>` em `docs/reviews/`, `docs/qa/` e `docs/security/`. Cada um dos 23 itens tem os três pareceres, todos `aprovado`.
- **Regras e invariantes:** contra a main, `tests/config.json` e `tests/fixtures/metricas-texto.json` não mudam. Em `docs/regras/` muda só `R-DECISAO.md:38`: o #1136 acrescenta `dono: <main|custo|trava|escopo>` à Obs do painel "Aguardando o dono"; nada sai (o "um comando, um efeito" e o `comando: —` com `decisão:` seguem). Arquivos protegidos tocados: `.claude/CLAUDE.md` (#1137, corte do patch no .9, só acrescenta), `.githooks/pre-push` (#1138, patch aplicado pelo dono), `hooks/conformidade.py` (#1124, #1128, #1129), `.github/workflows/catraca.yml` (#1133, #1141) e `espera.yml` (#1117).
- **Mutantes antigos:** 26 declarações antigas mudam e nenhuma sai; em cada uma o número de mutantes (`"de"`) é o mesmo da main. As trocas acompanham o código que se moveu (nomes, argumentos novos, `LIMITE_CANDIDATOS` → `LIMITE_DA_LEVA`). Nas de `v048-espera-amarela*`, os mutantes seguem o novo desenho da Espera (#1117: gatilho `workflow_run` e consulta pelo id do run) e passam a cobrir as guardas novas (nenhum laço de espera, só run de PR, só CI e Catraca).
- **Testes removidos:** 11 `def test_` saem e 279 entram. Os que saem são do comportamento trocado e estão declarados nos PRs: dois do #1136 (ORDEM DO DONO 28/11 21:44, item 4; o do cartão em duas seções virou recusa, mais estrito), o `test_ln_lendo_objeto_pelo_rev_parse_segue_livre` do #1124 (o caso passa a recusar, aperta), sete da Espera antiga (#1117, polling trocado pelo fim do run, com testes do desenho novo) e o `test_7b` protegido da catraca (#1141, DECISÃO DO DONO 02/12 14:05: "aceito a troca do teste protegido").

## Regras afrouxadas desde a 0.48.6 (para o PR homolog → main)
Cruzei os rótulos dos 23 merges da leva (`gh pr view`): 20 têm `afrouxa-regra`, exatamente os 20 da tabela "Regras afrouxadas" do corpo do #1144; #1121, #1132 e #1140 estão sem rótulo, como a tabela da leva diz. Abaixo, o que conferi no diff e na fonte da decisão.

| PR | Afrouxa de fato | Regra / alcance (conferido no diff) | Decisão | Destaque no título |
|---|---|---|---|---|
| #1125 | sim | guarda de versão do projeto em `bin/forge-check`: cópia uma correção abaixo (mesmo X.Y) segue com aviso | ordem do dono 01/12, item 22 (`docs/kanban/historico.md`, citada nos pareceres do item) | sim |
| #1129 | sim | `hooks/conformidade.py` (R-VERIFY de `core.hooksPath`): a leitura fica livre, a escrita segue recusada | ORDEM DO DONO 2026-11-28 07:48 (v048.md:234): "core.hooksPath: liberar só a leitura" | sim |
| #1130 | sim | `bin/forge-check entrega`: PQ local que passa do prazo com o CI do PR verde fica pendente com aviso | DECISÃO DO DONO 2026-11-29 21:29 (v048.md:283) | sim |
| #1136 | sim | `bin/forge-check proximo` só manda ao dono main, custo, trava e escopo; dois testes trocados | ORDEM DO DONO 2026-11-28 21:44, item 4 (v048.md:250) | sim |
| #1138 | sim | `.githooks/pre-push` (ADR 0003 item 1): a rodada pesada espera o semáforo; nenhuma checagem sai | ORDEM 28/11 21:44 item 7; DECISÕES 02/12 05:18, 05:28 e 11:35 (v048.md:378) | sim |
| #1141 | sim (teste protegido) | `test_7b` da catraca trocado; a regra fica mais forte (limpeza não cancela a Catraca) | DECISÃO DO DONO 2026-12-02 14:05 (v048.md:381) | sim |
| #1122 | não | `tests/catraca.py`: o pr-texto reprova acima de 150 linhas sem a exceção do H1, endurece | DECISÃO DO DONO 2026-11-30 08:13 (v048.md:296) | sim |
| #1137 | não | `.claude/CLAUDE.md`: só acrescenta o corte no .9 à regra de versão | DECISÃO DO DONO 02/12 11:35 (abertura) | sim |
| #1126 | não | forma do ID de etapa: `proximo --etapa` aceita até 5 dígitos | - | sim |
| #1127 | não | voltas contam pelos selos do Histórico, aperta | - | sim |
| #1131 | não | volta conta pelo sha dos bytes, aperta | - | sim |
| #1117 | não | workflow Espera dispara pelo fim do run; mesmo veredito e checks | - | sim |
| #1099 | não | `bin/forge-check entrega`, parecer ancorado | - | não |
| #1123 | não | catraca do PR da main com conferência de falha fechada, aperta | - | não |
| #1124 | não | `hooks/conformidade.py`: link de `.git/objects/` recusa também pelo rev-parse, aperta | - | não |
| #1128 | não | `hooks/conformidade.py`: linha de selo, conferência ou decisão não sai à mão, aperta | - | não |
| #1133 | não | `catraca.yml`: rótulo não cancela a rodada; a revogação vence | - | não |
| #1134 | não | `bin/forge-check`, grupo A dos briefs | - | não |
| #1135 | não | `bin/forge-check entrega`, merge de item na branch do grupo | - | não |
| #1139 | não | `bin/forge-abrir-pr` abre em rascunho sem o rótulo; a catraca do CI segue exigindo o rótulo | - | não |

Os seis que afrouxam de fato trazem o destaque no título e uma decisão do dono que li na fonte. Os catorze rotulados sem afrouxamento real trazem `Rótulo: sem afrouxamento real (catraca)` ou a decisão no corpo; os sem destaque no título não afrouxam, então não há achado. A marca #1144 não afrouxa nada.

## Achados
- A1 (recomendado) CHANGELOG.md:18 · A tabela "Regras afrouxadas" do corpo do #1144 dá ao #1129 (afrouxa de fato) só o motivo, sem a decisão; copie para o PR homolog → main a ORDEM DO DONO 2026-11-28 07:48 ("core.hooksPath: liberar só a leitura") e a do #1125 (01/12, item 22).
- A2 (recomendado) CHANGELOG.md:7 · O "Como medir" do corpo do #1144 ainda diz "a seção 0.48.7 tem 23 entradas"; são 23 fragmentos e 27 entradas. É o A1 da marca, sem correção; ajuste o texto antes do PR da main.

## Parecer
Aprovado. As duas versões batem em 0.48.7, e os 23 fragmentos entraram na seção 0.48.7 e saíram de `changelog.d/`. A leva contra a main tem os 23 itens esperados, cada um com os três pareceres aprovados; nenhuma invariante, mutante ou declaração sai, e os testes removidos são do comportamento trocado e declarado. Dos 20 PRs rotulados, seis afrouxam de fato (#1125, #1129, #1130, #1136, #1138, #1141), cada um com uma decisão do dono na fonte. O CI do e12b14d3 e o do head 2d5c783e estão verdes, com a instalação de ponta a ponta. Os dois achados são texto do corpo do PR, não do diff, e não bloqueiam.
