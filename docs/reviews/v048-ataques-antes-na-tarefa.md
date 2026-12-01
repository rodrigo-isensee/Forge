---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 79b9616ec1a0f11955fa301d5221b865c0b4d151
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.965, PR 1089, ataques escritos antes na tarefa protegida)

1ª rodada, só o diff contra a develop (Base-sha 8ed2ca2afb63c0611727d28ab539a8709751161b): `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/mutantes/checagem-do-brief.json` e o fragmento `changelog.d/v048-ataques-antes-na-tarefa.md`.

## CI
- ci: 79b9616ec1a0f11955fa301d5221b865c0b4d151 verde

`gh pr checks 1089` no head: suíte 1/5 a 5/5, bateria (passos, verificações longas, python 3.14), instalação, teto de pulados, catraca (conferência) e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera dos pareceres.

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

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/SKILL.md:12 · "crie a sua antes (senão o brief oferece...)" perdeu o complemento "de delegar"; o título da seção cobre, mas lido isolado o "antes" fica solto. Se sobrar caractere numa próxima edição, devolver "antes de delegar".

## Sondas
