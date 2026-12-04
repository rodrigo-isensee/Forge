---
tipo: review
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: deb70e048192b5b83b6e2d146188b9aee2b9e3de
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: release-0.48.8, marca da 0.48.8 e leva contra a main (E2.1)

Esta é a 1.ª rodada. Revisei o `Revisar-sha` deb70e04 do PR #1173 (a marca) numa cópia de revisão só minha (`~/.forge-contrib/wt/v049-marca-0488-tech-lead-3`, criada pelo `forge-copia clone --revisao`). O head do PR é a7f45e0e: sobre a marca vêm só os três pareceres dela (`docs/reviews/`, `docs/qa/` e `docs/security/v049-marca-0488.md`, todos `aprovado` no deb70e04). Revisei a marca (8e56f7f1, o merge da `develop` 85961e95, que trouxe o #1170, e o `release --anexar` deb70e04) e a leva `origin/main..deb70e04`. A leva tem 21 PRs mesclados na `develop` desde a v0.48.7 (main em 21ccd90d, merge-base fc910564), mais a marca. Ela soma 188 arquivos, com 9.165 inserções e 246 remoções.

## CI
- ci: deb70e048192b5b83b6e2d146188b9aee2b9e3de verde

`gh run list --commit deb70e04` mostra o CI 47273131543, a Catraca 47273131607 e a Obsoletas 47273131600, todos `completed/success`. No head a7f45e0e, `gh pr checks 1173` dá rc 0. O run CI 47275143263 (headSha a7f45e0e conferido, evento `pull_request`) e a Catraca 47277684124 dão `pass` em todos os checks do PR:
- a suíte, partes 1/10 a 10/10 (python 3.12);
- a bateria: passos, verificações longas, python 3.14 e pareceres;
- a instalação de ponta a ponta (python 3.14);
- o teto de pulados e a árvore já provada na develop;
- a catraca e a catraca (conferência).

Os jobs de push na develop e a cobertura informativa aparecem `skipping`, como em todo PR. Não rodei a suíte de novo. À mão, rodei só `bin/forge-changelog conferir-release` no deb70e04, que deu `ok: changelog.d/ sem fragmentos pendentes` (rc 0).

## Marca
- **Versão:** `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.7 para 0.48.8, um patch da série de releases. A main está em 0.48.7. O `CHANGELOG.md` abre `## [0.48.8] - 2026-12-04` abaixo de `## [Não publicado]` e acima da 0.48.7. Contra a main, o arquivo só ganha linhas (26 inseridas, nenhuma removida).
- **Fragmentos:** a marca apaga 21 fragmentos, um por PR da leva. Contra a main, `changelog.d/` fica só com o `README.md`. A seção 0.48.8 tem 21 entradas em Adicionado, Alterado e Corrigido, uma por fragmento. O parecer da marca (`docs/reviews/v049-marca-0488.md`) já as conferiu linha a linha, e não repito a conferência.
- **Diff da marca:** contra o #1170 (85961e95^2) são 24 arquivos: os 2 manifestos, o CHANGELOG e os 21 fragmentos apagados. Não há código. O corpo do PR explica os 21 itens: 20 no corte d6e1ff57, mais o #1170, que entrou antes do envio pelo merge 4193061f.
- **Rascunho:** o PR #1173 está pronto (`isDraft: false`), com as três revisões da marca no head.

## Leva contra a main
- **PRs:** `git log --first-parent origin/main..deb70e04` mostra 20 merges, do #1147 ao #1169. O #1170 vem pelo merge da `develop` (4193061f, segundo pai do 85961e95). São exatamente os 21 itens da tabela do corpo do #1173, sem item faltando nem sobrando. Os 21 estão `MERGED` com base `develop`.
- **Pareceres por item:** procurei `branch: melhoria/<slug>` em `docs/reviews/`, `docs/qa/` e `docs/security/` no deb70e04. Cada um dos 21 itens tem os três pareceres, todos `aprovado`. Os oito que tocam CI, hook ou máquina também têm parecer de devops `aprovado`: #1147, #1148, #1154, #1155, #1160, #1162, #1165 e #1166.
- **Regras e invariantes:** contra a main, nada muda em `tests/config.json`, `tests/fixtures/metricas-texto.json`, `docs/regras/`, `agents/`, `.claude/CLAUDE.md` e `.githooks/`. Arquivos protegidos tocados:
  - `hooks/conformidade.py` (#1161): +52 linhas e nenhuma removida; é a trava nova do registro de autoria.
  - `hooks/pesado.py` (#1155, #1162).
  - `hooks/agentes.py` (#1147, #1169).
  - `hooks/medir-maquina.py`, novo, e a entrada dele em `hooks/hooks.json` (#1148), no `PostToolUse`, só com anotação.
  - `.github/workflows/catraca.yml` (#1160 e #1166), com o gatilho `ready_for_review` e o nome do agregador em espera.
  - `ci.yml` (#1166): só o nome do agregador em espera e comentários.
  - `espera.yml` (#1166): passa a casar pelo nome do job; contexto, permissões e gatilhos ficam iguais.
- **Mutantes antigos:** 22 declarações antigas mudam e nenhuma sai. Em cada uma, o número de mutantes é o mesmo da main (conferi as 22 com `json.load`). Entram 32 specs novas.
- **Testes removidos:** sai 1 `def test_` e entram 188. O que sai é o `test_exige_troca_os_checks_exigidos` do #1165 (48a0465d). O `--exige` passou a somar aos exigidos do ruleset em vez de trocá-los, e o teste virou `test_exige_soma_aos_do_ruleset`, com o mutante M8 realinhado a ele. É troca de comportamento, e o novo aperta.

## Regras afrouxadas desde a 0.48.7 (para o PR homolog → main)
Cruzei os rótulos dos 21 merges da leva com `gh pr view`. Catorze têm `afrouxa-regra`, exatamente os 14 da tabela "Regras afrouxadas" do corpo do #1173. Os sete sem rótulo (#1143, #1147, #1154, #1157, #1162, #1163 e #1165) aparecem com `-` na tabela da leva. As duas fontes de decisão (`docs/pedidos/release-0.48.8.md` e `v049.md`) não têm nenhuma linha DECISÃO DO DONO, como o brief diz. A decisão de cada afrouxamento é, então, o rótulo, que só o dono aplica. Abaixo, o que conferi no diff contra a main.

| PR | Afrouxa de fato | Regra / alcance (conferido no diff) | Decisão | Destaque no título |
|---|---|---|---|---|
| #1164 | sim | `bin/forge-check brief gerar --volta` (R-PROVA na volta). Sem `entrega conferida` da branch, a volta nasce também do parecer `reprovado` da mesma branch quando ele é o último `parecer conferido` do Histórico (`reprovado_conferido_no_head`, bin/forge-check:5434). O escopo deixa de ser "já conferido", e o fora do brief anterior vai ao Jarvis. O merge segue exigindo a entrega conferida do head | rótulo do dono; nenhuma linha DECISÃO DO DONO na fonte | sim |
| #1160 | não, contra a main | `catraca.yml` ganha o gatilho `ready_for_review` (dois jobs leves, sem minuto cobrado). O C1 do vigia, guarda de R-CUSTO, nasce nesta leva (#1152) e já sai com a exceção estreita só para a catraca; na main ele não existe | rótulo do dono | não |
| #1166 | não | nome próprio do agregador em espera em `ci.yml` e `catraca.yml`; o `espera.yml` casa pelo job, com o mesmo contexto, as mesmas permissões e os mesmos gatilhos | rótulo do dono | não |
| #1156 | não | `forge-check pr` junta numa linha os shas de parecer que o git não lê; o veredito não muda | rótulo do dono | não |
| #1161 | não | `hooks/conformidade.py`: trava nova do registro de autoria, só acréscimo; aperta | rótulo do dono | não |
| #1167 | não | a autorização lê o CRLF da frente do parecer como LF | rótulo do dono | não |
| #1169 | não | `hooks/agentes.py`: reserva vencida de outro namespace de PID conta como sessão morta | rótulo do dono | não |
| #1158 | não | `brief gerar --volta` mede o tamanho do item a cada volta; nenhuma recusa sai | rótulo do dono | não |
| #1153 | não | `forge-check`: perguntas ao git em lote, mesmo resultado | rótulo do dono | não |
| #1155 | não | hook `pesado`: a fila passa a ser fila de verdade; aperta | rótulo do dono | não |
| #1148 | não | hook novo `medir-maquina`, só anotação, sem bloqueio | rótulo do dono | não |
| #1150 | não | `versoes_que_citam` lê cada blob uma vez, mesmo resultado | rótulo do dono | não |
| #1152 | não | controle novo `bin/forge-vigia` (volta a rascunho o PR reprovado) | rótulo do dono | não |
| #1170 | não | o status do autor só vale com o parecer conferido; aperta | rótulo do dono | não |

Só o #1164 afrouxa de fato, e ele traz o destaque no título (`[afrouxa-regra: R-PROVA na volta, merge segue exigindo a entrega]`). Os treze rotulados que não afrouxam trazem `Rótulo: sem afrouxamento real (catraca)` ou o motivo no corpo. Como não afrouxam, a falta de destaque no título não é achado. A marca #1173 não afrouxa nada.

## Achados
- A1 (recomendado) bin/forge-check:5434 · O corpo do #1164 diz "sem afrouxamento real", mas o título e a leitura do diff dizem que afrouxa (a volta nasce sem entrega conferida). Na tabela do PR homolog → main, dê ao #1164 "afrouxa: sim", com a regra (R-PROVA na volta) e o contrapeso (o merge exige a entrega).
- A2 (recomendado) CHANGELOG.md:7 · A develop andou depois do corte (#1168 e #1172, a9fa23d7). Os "Riscos" do #1173 preveem um merge com `release --anexar`, o que muda o `Revisar-sha` deste parecer. No E3.1, promova o commit da marca, sem a ponta da develop, ou anexe e peça a revalidação.

## Parecer
Aprovado.
- As duas versões batem em 0.48.8. Os 21 fragmentos entraram na seção 0.48.8, com 21 entradas, e saíram de `changelog.d/`.
- A leva contra a main tem os 21 itens esperados, cada um com os três pareceres aprovados (e o de devops onde o item toca CI, hook ou máquina).
- Nenhuma invariante, regra com ID, mutante ou declaração sai. O único teste removido foi trocado por um mais estrito.
- Dos 14 PRs rotulados, só o #1164 afrouxa de fato. Ele traz o destaque no título e o rótulo do dono, sem linha DECISÃO DO DONO na fonte.
- O CI do deb70e04 e o do head a7f45e0e estão verdes, com a instalação de ponta a ponta.

Os dois achados são texto do PR da main e ordem da promoção, não defeitos do diff, e não bloqueiam.
