---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p1-rollback
commit: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1111, BP15 P1, rollback no modelo; E14.1129)

Primeira rodada. Diff contra a `develop` (`37048f5a...21ba4856`): 8 arquivos, +124/-5. Desenho: linha P1 de `docs/arquitetura/bp15-entrega-de-produto.md` (seção "Deploy com rollback (P1)" e linha P1 da tabela de corte).

- ci: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b verde

`gh pr checks 1111` no head 21ba4856: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas), instalação, catraca (conferência), teto de pulados e árvore já provada, todos `pass`; `bateria (espera parecer)` pendente, como esperado antes do parecer.

## Achados
- A1 (recomendado) skills/observabilidade-incidentes/SKILL.md:21 · "antes da causa" ficou ambíguo (pode ler-se como antes de a causa ocorrer); o dever de conter antes de investigar segue, mas "antes de achar a causa" ou "antes de investigar" diz isso sem margem, se o teto de caracteres der folga.

## Parecer
Aprovado. O PR entrega o que a linha P1 pede, sem mais: `rollback.passos` no formato do `pos-release.passos`, com os cinco passos do desenho (tag anterior, mesmo artefato, saúde, smoke, versão e hora) só como exemplo comentado; `rollback.md` com ensaio e depois real e alvo explícito; o comentário de "Riscos e pendências" do modelo de PR pede como desfazer e a migração com volta ou "sem migração", sem seção nem recusa nova; as duas skills apontam para `rollback.passos`. Sem script novo, como o desenho manda.

Linhas reescritas para caber no teto (`tests/fixtures/metricas-texto.json`), julgadas uma a uma:
- `skills/ci-cd/SKILL.md:44`: saíram o verbo "confira" e o negrito; ficaram "reimplantar a anterior" e "migração reversível antes do deploy". Nenhum dever saiu: a exigência de migração com volta antes do deploy continua na linha e o princípio "Reversível" da mesma skill (linha 16) diz que o caminho de volta é escrito e testado e que migração sem volta não vai a produção, o que cobre o "confira".
- `skills/observabilidade-incidentes/SKILL.md:21`: "(rollback, `ci-cd`) vem antes de achar a causa" virou "(`ci-cd`, `rollback.passos`) antes da causa". A ordem conter-antes-de-investigar e o ponteiro para a `ci-cd` seguem; ganhou o ponteiro aos passos. Só a redação ficou ambígua (A1, recomendado).

`bin/forge-testes` (MAPA, primeira regra que casa): conferi o roteamento na base e no head para `skills/ci-cd/SKILL.md`, `skills/observabilidade-incidentes/SKILL.md`, `skills/produto-criterios/SKILL.md`, `agents/devops-engineer.md`, `rollback.{md,passos}`, `pos-release.md` e `scripts/pos-release`: o head é superconjunto da base em todos (só acrescenta `test_modelo_rollback`; `test_skills_v0442` continua para observabilidade, produto-criterios e devops-engineer). Nada saiu do mapa.

Testes: `tests/test_modelo_rollback.py` cobre os quatro critérios do desenho (modelo recusado com rc 2 e "nenhum comando rodou"; exemplo descomentado roda os cinco passos na ordem e termina em `pos-release: OK`; real com alvo de ensaio recusa sem rodar nada; explicação e skills citam os passos). O subprocesso roda com ambiente limpo (só `PATH`, `LC_ALL` e a variável do alvo) e chama `bash`, não Python. Rodei os afetados no head: `test_modelo_rollback` (4), `test_pos_release` (20), `test_skills_v0442` (4) e `test_metricas_texto` (2), todos OK.

Guardas: nenhuma linha de guarda mudou (as mudanças em `bin/forge-testes` são entradas de mapa), então não há mutante a declarar, como o PR diz. Tamanho (H1): código fora testes e docs fica em 6 linhas no `bin/forge-testes`, longe do teto. Neutralidade: exemplo com valores inventados, sem nome de projeto. Changelog em fragmento, `CHANGELOG.md` intocado. Commit único, Conventional Commits em português.
