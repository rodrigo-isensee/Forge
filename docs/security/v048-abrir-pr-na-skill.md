---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-na-skill
commit: 085cbf0e0c8e4ec0c8ed07963ea5e3511e5aca51
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1094, E14.1008)

Gatilhos: controle da fábrica (texto normativo de skill do Jarvis, R-SEGURANCA), invariante em tests/config.json.

Escopo: só o diff `origin/develop...085cbf0e` (skills/briefs-e-conferencia/SKILL.md, tests/config.json, tests/test_forge.py, changelog.d/v048-abrir-pr-na-skill.md).

## Resumo
- **Nada afrouxou no selo.** A frase tirada "Brief editado pede selo novo" segue na fonte da regra (docs/regras/R-BRIEF.md:13) e é imposta pela ferramenta: o hook `agentes` recalcula o sha256 do brief de agora e recusa outro hash (hooks/agentes.py:1191-1212), com o caso "brief editado" em tests/test_agentes_hash_brief.py. O passo 4 da skill (SKILL.md:14) mantém "recusa brief sem selo ou com outro hash". As outras compactações (passo 3, conferente opcional, "Divergência com o `Provas:`", "`forge-check classe` ... no mesmo head") não tiram dever: R-PROVA e R-REVIEW seguem citados nos mesmos lugares. O invariante novo só acrescenta.
- **O texto manda o Jarvis fazer o que o hook não deixa** (A1). A skill é "Texto do Jarvis" (SKILL.md:7) e o passo 2 passa a mandar `forge-abrir-pr` para abrir o PR em rascunho. Abrir PR é de `tech-lead` só (hooks/conformidade.json:24, `pr_criar`; diretriz "Jarvis só interface", hooks/conformidade.py:3685-3690; agents/tech-lead.md:38). O hook barra `gh pr create` do jarvis, mas não vê o `gh pr create` que o bin/forge-abrir-pr roda por dentro (bin/forge-abrir-pr:203): a sonda S1 libera com código 0. O texto novo transforma uma lacuna do hook em caminho instruído para contornar R-CONFORMIDADE.

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/SKILL.md:12 · Texto do Jarvis manda abrir PR com forge-abrir-pr; pr_criar é só do tech-lead (hooks/conformidade.json:24) e o texto instrui o contorno (S1: código 0). Atribua o passo ao tech-lead ("o tech-lead abre em rascunho com forge-abrir-pr ...") ou tire do texto do Jarvis.

## Sondas
- S1 · fixture fila22-sessao-forge-jarvis-pr-create-bloqueia (papel jarvis) com `forge-abrir-pr v048 --titulo t`, seções e o brief selado do pedido · espera: a skill do Jarvis só manda o que o papel dele pode rodar · obtido: código 0, o texto leva o jarvis a abrir PR

## Detalhe dos achados
**A1.** Evidência: SKILL.md:7 ("Texto do Jarvis") e SKILL.md:12 (passo 2, "PR em rascunho: `forge-abrir-pr ...`"); hooks/conformidade.json:24; hooks/conformidade.py:3685-3690; bin/forge-abrir-pr:203. Controle (mesma fixture, comando original `gh pr create --draft ...`): código 2, "R-CONFORMIDADE: gh pr create é de tech-lead (papel: jarvis)". Com `forge-abrir-pr` e com `bin/forge-abrir-pr`: código 0. Caminho: o Jarvis (ou o autor a quem ele copie o passo no brief, papel `dev`/`qa`) segue a skill e abre o PR, que a política reserva ao tech-lead; o PreToolUse só vê a linha de comando, não o subprocesso. Severidade: média (contorno de controle de papel da fábrica, sem dado nem segredo; o PR nasce em rascunho e o merge segue barrado). Correção mínima (dono: autor da branch, P): reescrever o trecho para nomear o `tech-lead` como quem roda o `forge-abrir-pr` (ou mover o apontador para agents/tech-lead.md:38).

Recomendação (vai a ideias, não a volta, pela ordem do dono em vigor "Trava que lê grafia de comando não ganha volta, vai a ideias; proteção real: ambiente ou GitHub"): o hook `conformidade` barrar o `forge-abrir-pr` do jarvis seria trava pela grafia do comando; a proteção real de quem abre PR fica no ambiente ou no GitHub. Não bloqueia este PR.

Fora do meu domínio, ao `tech-lead`: o exemplo do passo 2 omite `--titulo`, obrigatório no `--help` do comando (sairia com 2); o teste novo confere só as opções citadas, não as obrigatórias.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, git e o executor de fixtures do próprio repositório (tests/test_hooks.py) para S1. Sem dependência nem workflow no diff: varredura de segredos e de workflows não se aplica.

CI no head do PR (15fe6104, só pareceres sobre 085cbf0e): run 46605204412 com suíte 1/5 a 5/5, bateria, catraca e instalação em success; só bateria (pareceres) falha, o portão que espera os pareceres deste head.

- ci: 15fe6104e8f076ed9bdec97ff4c131f5ff8de5f4 verde
