---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: 7290aaec0155e828abd5c573fa317b3e22c32f35
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.484, PR 1027, 1ª rodada no head 7290aaec)

Escopo lido: `git diff 1e2ac345...7290aaec` (Base-sha do brief): `bin/forge-ritmo` (64 linhas de código, dentro do teto H1), `tests/test_ritmo.py` (classe `Tetos`), `tests/mutantes/v048-metricas-tetos-retro.json` e `-2.json`, `skills/kanban-metricas/SKILL.md`, `changelog.d/v048-metricas-tetos-retro.md`. Item da etapa E14.431 (MEDIDA-TETOS-RETRO).

## Verificação
- CI do head 7290aaec (run 46291891439), lido na hora do parecer: bateria, instalação, catraca e conferência verdes; suíte 1/5 a 5/5 ainda pendente. Sem a linha de CI verde: o parecer reprova por A1, não pelo CI.
- Testes do diff, à mão: `python3 -m unittest tests.test_ritmo` · 23 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1` nas duas specs · M1 a M15 morreram.
- Leitura das regras "leitura" de `docs/engineering/praticas.md` que alcançam o diff (nomes, tamanho, duplicação; regras com ID): funções curtas e com nome claro; só leitura, como o pedido manda.
- Histórico real: `forge ritmo tetos --desde 6a45a92c1` (primeiro commit) dá `subiram=0 sem-motivo=0`; conferi à parte os 4 commits que mexeram em `docs/regras/orcamento.json` e os de `limite_linhas`: nenhum teto subiu, a saída bate.

## Achados
- A1 (bloqueante) bin/forge-ritmo:105 · `git log -- caminho` lê o caminho a partir da pasta atual: rodado de uma subpasta do repositório, um teto que subiu some e sai `subiram=0`, rc=0 (S1). O `config_do_projeto` do mesmo script usa a raiz (`--show-toplevel`). Use `:/caminho` ou cwd na raiz, com teste rodado de subpasta.
- A2 (recomendado) bin/forge-ritmo:10 · A doc iguala "assunto do commit" ao "título do PR", mas a develop usa merge commit (ADR 0012): o título fica no corpo do merge, que `--no-merges` pula. Em 5 de 6 PRs recentes com afrouxa-regra no título, nenhum commit do ramo o tem no assunto: dá `sem-motivo` falso.
- A3 (recomendado) skills/kanban-metricas/SKILL.md:37 · A skill vale para todo projeto, mas os dois arquivos lidos são do repositório do Forge; num projeto o comando sempre diz `subiram=0`. Diga que a linha é da retrospectiva do Forge.

## Sondas
- S1 · repo temporário, tests/config.json limite_linhas.agente 110->200 num commit, `forge-ritmo tetos --desde HEAD~1` rodado em sub/ · espera: linha do teto 110->200 e rc=1 (como na raiz) · obtido: `tetos: subiram=0 sem-motivo=0`, rc=0

## Parecer
Reprovado por A1: defeito provado com gatilho comum (o `forge` não muda de pasta, e o subcomando irmão já resolve a raiz), e a falha é silenciosa: a medida diz "nada subiu" com rc=0. Correção pequena no autor: pathspec `:/` (ou `cwd` da raiz no `git()`) e um teste em `Tetos` que roda de uma subpasta. A2 e A3 não devolvem: o brief declara a regra do motivo pelo assunto como limite; A2 registra a evidência de que, com o merge commit, o limite gera falso `sem-motivo` e a frase da doc está errada, para virar cartão (sonda: ramo com `feat: sobe no ramo` 110->300 e merge --no-ff com o corpo `[afrouxa-regra: ...]` sai `sem-motivo`, rc=1). Na volta, revalido só o delta.
