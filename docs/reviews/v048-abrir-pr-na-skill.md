---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-na-skill
commit: 085cbf0e0c8e4ec0c8ed07963ea5e3511e5aca51
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1006, PR 1094, a skill de briefs aponta o forge-abrir-pr)

Diff lido contra a `develop` (Base-sha 139e8663e17ed955b9e8cc41a4e7627e88de3cb7): `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/test_forge.py` e o fragmento `changelog.d/v048-abrir-pr-na-skill.md`. Um commit (085cbf0e), Conventional Commits em português, dentro do teto H1 (só documentação e teste).

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/SKILL.md:12 · A forma apontada, `forge-abrir-pr <p> --secoes <arq> --brief <brief>`, omite `--titulo`, que o comando exige: rodada como escrita, sai com erro do argparse (S1). Inclua `--titulo <t>` e faça o teste conferir as opções obrigatórias do `usage:` do --help.
- A2 (recomendado) skills/briefs-e-conferencia/SKILL.md:12 · O ponteiro do PR em rascunho caiu no passo 2 de "Antes de delegar", que trata do texto do brief; quem abre o PR é o autor ou o tech-lead (R-LIMITES). Diga quem roda e quando, ou mova para a seção da entrega.

## Sondas
- S1 · `python3 -I bin/forge-abrir-pr v048 --secoes x --brief y` · espera: o comando aceita a forma da skill · obtido: `forge-abrir-pr: error: the following arguments are required: --titulo`

## Nenhuma regra sumiu
- "Brief editado pede selo novo" saiu da skill, mas a regra segue no texto único `docs/regras/R-BRIEF.md:13` e na própria skill, linha 14, pelo hook `agentes` que "recusa brief sem selo ou com outro hash": brief editado tem outro hash. Nada perdido.
- As outras três reescritas ("rode de novo" → "repita"; "Compare a saída ao `Provas:`… divergência volta" → "Divergência com o `Provas:`… volta"; "Depois, `forge-check classe`" → sem "Depois", na ordem da lista) mantêm o sentido.
- Os invariantes de `skills/briefs-e-conferencia/SKILL.md` em `tests/config.json` continuam na skill (o de `autor-ate-o-merge` é regex e não foi tocado); `test_forge.RegrasInviolaveis` passa. Saldo de caracteres: 2782 → 2781.

## Verificação
- Checks: o `gh pr checks 1094` no 085cbf0e tem tudo `pass` fora `bateria (espera parecer)`, que aguarda o parecer.
- Teste novo `test_forge.AbrirPrApontadoNaSkill` verde; mutantes à mão: tirar o ponteiro da skill deixa vermelhos o teste novo e `RegrasInviolaveis` (2 falhas); trocar `--secoes` por `--sekoes` dá "--sekoes citado na skill e ausente do forge-abrir-pr --help". O teste é de comportamento (roda o `--help` real, `-I`, ambiente limpo).

## Parecer
Reprovado por A1: a skill aponta uma chamada que falha sempre (falta o `--titulo` obrigatório), e o teste novo não pega isso porque confere só as opções citadas, não as exigidas. Corrigir na skill e no teste; A2 é recomendado e vira cartão se não entrar na volta.

- ci: 085cbf0e0c8e4ec0c8ed07963ea5e3511e5aca51 verde
