---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 7aae99b6330a6815b0aea873f793908f5ff9e078
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.965, PR 1089, ataques escritos antes na tarefa protegida)

1ª rodada, só o diff contra a develop (Base-sha 8ed2ca2afb63c0611727d28ab539a8709751161b): `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/mutantes/checagem-do-brief.json` e o fragmento `changelog.d/v048-ataques-antes-na-tarefa.md`.

## CI
- ci: 7aae99b6330a6815b0aea873f793908f5ff9e078 verde

`gh pr checks 1089` no head 7aae99b6: suíte 1/5 a 5/5, bateria (passos, verificações longas, python 3.14), instalação, teto de pulados, catraca (conferência) e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## O que mudou
- Item 2 de "Antes de delegar": tarefa em algo protegido (gatilho de `R-SEGURANCA`) leva no brief, escritos antes pela `security-engineer`, até 3 linhas com os ataques que ela vai testar. Faz o que o item pede, nem mais nem menos.
- Invariante novo em `tests/config.json` protege a frase; o M5 da `checagem-do-brief` foi alinhado ao texto novo (`estado do remoto` virou `remoto`).

## Compactação sem perda de regra
Lido palavra a palavra (`git diff --word-diff`). Cada corte é sinônimo ou redundância com o contexto:
- `antes de cada delegação` → `ao delegar`; `de um agente` cortado; `estado do remoto` → `remoto`; `desenho, com` → `desenho:`.
- `crie a sua antes de delegar` → `crie a sua antes` (a seção já é "Antes de delegar"); `o brief avisa e oferece` → `o brief oferece`.
- `hash do selo` → `hash`; `com hash diferente em todo tipo que escreve` → `de hash diferente em agente que escreve` (a exceção conferente e `Explore` ficou); `o parecer roda junto` → `parecer em paralelo`.
- `dúvida de conteúdo` → `dúvida` (a descrição da skill mantém "dúvida de conteúdo"); `PQ que sabe conferir` → `PQ que sabe`; `Compare a saída com o bloco` → `Compare-a ao`; `portões da classe numa passada, em paralelo` → `portões dela em paralelo, no mesmo head`; `Avise da receita` → `Cite a receita`.
- Ficaram intactos: limite de 10.000 caracteres, selo e hash, hook `agentes`, Z10, "Nunca escreva essa linha à mão", brief de volta (H2, `R-CUSTO`), as remissões a `conferencia-da-entrega.md`, `autor-ate-o-merge.md` e `envio-de-parecer.md`.
- Tamanho: 431 → 423 palavras, 2784 → 2781 bytes; saldo zero no orçamento confirmado.
- `git grep` das frases cortadas fora de pedidos e pareceres: nenhuma referência à skill (os acertos em `docs/regras/R-PROVA.md`, `hooks/agentes.py` e testes de hook têm texto próprio, não dependem desta skill).
- Todos os invariantes da skill em `tests/config.json` e o único mutante que mira a skill (M5) ainda acham o texto na fonte.

## Verificado à mão (só o que o diff toca)
- `python3 -m unittest tests.test_modelos_projeto.ChecagemDoBrief`: 7 testes, OK.
- `python3 -m unittest tests.test_forge -k invariant`: 2 testes (regra e porquê do invariante, legado só encolhe), OK.
- `bin/forge-mutante tests/mutantes/checagem-do-brief.json --ids M5 --processos 1`: `M5 · morreu · skills/briefs-e-conferencia/SKILL.md:12`.

## Revalidação da volta 1 (7aae99b6)
Delta lido: `forge-check parecer delta docs/reviews/v048-ataques-antes-na-tarefa.md`, intervalo 79b9616e..7aae99b6; no domínio: `changelog.d/v048-ataques-antes-na-tarefa.md`, `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json` e as fixtures `tests/hooks/conformidade/brief-contrib-security-engineer-edit-bloqueia.json` e `-write-bloqueia.json`.
- Item 2: a `security-engineer` entrega os ataques (até 3 linhas) e o Jarvis os põe no brief antes do selo. Coerente com `hooks/conformidade.json:69-71`, que reserva `docs/briefs/` ao jarvis; o texto anterior mandava a segurança escrever onde o hook recusa (A1 da segurança).
- Invariante trocado para a frase nova; o teste de invariantes acha o texto na fonte.
- A1 deste parecer aplicado: "crie a sua antes de delegar" voltou.
- Fixtures novas: Edit e Write da `forge:security-engineer` em `~/.forge-contrib/docs/briefs/` esperam código 2 e "é do jarvis"; fixam a regra já existente do hook (nenhuma guarda de código mudou, sem mutante novo devido).
- Compactação: "Compare-a ao" virou "Compare a saída ao" (mais claro), "corrija o apontado" virou "corrija", "chame-o só com" virou "só para"; sem perda de regra. 423 → 427 palavras, 2781 → 2782 bytes; o orçamento de instrução passa no CI verde.
- Changelog alinhado ao texto novo.
- À mão: `python3 -m unittest tests.test_forge -k invariant` OK (2); `tests.test_modelos_projeto.ChecagemDoBrief` OK (7); `bin/forge-mutante tests/mutantes/checagem-do-brief.json --ids M5 --processos 1`: `M5 · morreu · skills/briefs-e-conferencia/SKILL.md:12`. As fixtures de hook rodam no `Hooks.test_fixtures` do CI, verde no head.

## Sondas
