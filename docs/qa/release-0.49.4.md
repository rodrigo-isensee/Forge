---
tipo: qa
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4-revalida
commit: 0e6c434b61b4315e5d001aba8f19621f4516d2e7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: release-0.49.4, revalidação no topo da develop com o 1341 (E3.7)

Escopo: delta `495f6eff..0e6c434b` (PRs 1341, 1343 e 1344). O parecer anterior (495f6eff, 15 itens, aprovado) segue valendo para o que não mudou; este o regrava no head novo porque `tests/fixtures/mutantes-pendentes.txt` mudou depois dele. Sem UX nem API. `origin/main` é ancestral do head.

## CI
- ci: 0e6c434b61b4315e5d001aba8f19621f4516d2e7 verde
- leitura: `gh run list --branch develop --commit 0e6c434b61b4315e5d001aba8f19621f4516d2e7`: `completed success` (CI, push na develop, merge do #1344). Não rerrodei a suíte inteira.

## O que mudou no delta
`git diff --stat 495f6eff 0e6c434b` fora de `docs/`: só `CHANGELOG.md` (+1 bullet, o 16.º do `[0.49.4]`), `tests/fixtures/mutantes-pendentes.txt` (-7 linhas) e 5 specs em `tests/mutantes/`. `git diff 495f6eff 0e6c434b -- hooks bin 'tests/*.py'` vazio: nenhum código de produção nem teste Python mudou.

## Critério → teste → resultado
| Item (PR) | Parecer de QA do item | Prova | Fronteira protegida | Resultado |
|---|---|---|---|---|
| 15 itens anteriores | `docs/qa/release-0.49.4.md` em 495f6eff | inalterados: nenhum arquivo de código ou teste no delta | n/a | ok (herdado) |
| mutantes ancorados, 7 ids sem pendência (1341) | `docs/qa/v049-pendentes-hooks.md` (aprovado, 0 bugs, head 5d1432fe) | 7 mutantes (M103-M106, M4, M3, A5) morreram lá; o diff das 5 specs aqui só dá mais contexto a `de`/`para` | `de` ambíguo; 7 linhas fora da lista de pendentes | ok |
| CHANGELOG `[0.49.4]` com 16 itens | leitura do diff | +1 bullet "Mutantes: M103…A5 ancorados … (AR-12)", batendo com as 7 linhas retiradas da fixture | n/a | ok |

## Provas desta passada
- Mutantes do delta: tentei `bin/forge-mutante` por spec e com `--ids` (M103-M106; M4; M3; A5). A ferramenta recusou todas as rodadas: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Não contornei a trava; os mutantes não foram rerrodados nesta passada. Vale a prova do item (7 mortos no 5d1432fe), porque `hooks/` é idêntico entre aquele head e este e as specs do delta são as do item.
- Sem teste pulado: o delta não toca `tests/*.py`.
- Vermelho antes do verde: não se aplica; não há teste novo no delta.
- Suíte inteira: a do CI do push (verde acima).

## Veredito
Aprovado no head 0e6c434b. Delta só de specs de mutantes, fixture e uma linha de changelog; CI de push da develop verde; 0 bugs críticos e altos. Ressalva: mutantes do delta não rerrodados por carga da máquina (trava respeitada).
