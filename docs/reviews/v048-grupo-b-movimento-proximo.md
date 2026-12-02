---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: c43227bc18b6cae5921e8306346ca28f4c2307ca
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, grupo B (PR 1136), volta 1, só o delta

E14.1435. Delta lido: `forge-check parecer delta` → intervalo `af72ae81..c43227bc` (1 commit de código, 9 arquivos: `bin/forge-check`, changelog.d, `docs/regras/R-DECISAO.md`, `skills/kanban-scrum/SKILL.md`, `skills/kanban-scrum/movimento.md`, duas specs de mutantes, `tests/test_proximo.py`, `tests/test_sobreposicao_quadro.py`). A 1.ª rodada (af72ae81) não é relida.

Sem a linha `ci:`: o run 46938413427 do head c43227bc concluiu `failure`, com a `suíte (python 3.12, parte 3/10)` vermelha (anotação: `test_forge.RegrasInviolaveis.test_trechos_obrigatorios`, `docs/regras/R-DECISAO.md`, trecho `um comando, um efeito`).

- testes afetados no head: `python3 -m unittest tests.test_proximo tests.test_acao_da_reprovacao tests.test_sobreposicao_quadro` → 129 OK
- reprodução local do vermelho do CI: `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` → FAILED (failures=1)
- mutantes do delta (`bin/forge-mutante --processos 1 --ids`): o de `tests/mutantes/v048-movimento-varios-2.json` (bin/forge-check:6098, seções sem repetição) morreu; os de `tests/mutantes/v048-proximo-so-do-dono-2.json` em bin/forge-check:9359, 8922 e 9361 (classe só na Obs) morreram; `--cobertura --base af72ae81`: a guarda de 9361 coberta por dois mutantes dessa spec

## Achados
- A1 (bloqueante) docs/regras/R-DECISAO.md:38 · A reescrita trocou "Comando: um comando, um efeito" por "Um comando, um efeito"; o invariante `um comando, um efeito` (tests/config.json:734) some e o CI do head fica vermelho. Volte o trecho em minúsculas, sem mudar o resto da frase.

## Sondas
- S1 · `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` no c43227bc · espera: OK · obtido: FAILED, "'um comando, um efeito' not found" em docs/regras/R-DECISAO.md

## Parecer
Reprovado só por A1, um invariante de texto quebrado pela reescrita da linha 38; o resto do delta fecha os achados da 1.ª rodada.

**A1 do review (classe na Obs).** `R-DECISAO`, `kanban-scrum/SKILL.md:39` e `movimento.md` ensinam `dono: <main|custo|trava|escopo>` na Obs, com PR para a main `dono: main` e aceite e rótulo `dono: trava`, e dizem que sem a classe o `proximo` devolve o passo ao Jarvis. Fechado.

**A2 do review (mensagem).** "ID em N linhas", com as seções sem repetição (`dict.fromkeys` mantém a ordem); teste novo do caso na mesma seção e mutante declarado em `tests/mutantes/v048-movimento-varios-2.json`, que morre. Fechado.

**A1 do QA (formato da Obs) e A1 da segurança (só a Obs).** O formato da Obs em `R-DECISAO` agora traz a marca; `cartoes_do_painel` lê só `cartao[-1]`, a Obs, e o teste `test_classe_fora_da_obs_nao_vale` põe `dono: main` no título e `dono: custo` noutra célula com a Obs `—` e sai passo do Jarvis; os testes que põem a classe na Obs seguem bloqueando, então `cartao[-1]` é mesmo a Obs. Fechados. O comentário do teste atribui o caso ao "A1 do QA"; pelo texto, é o A1 da segurança (cosmético, não bloqueia).

**Orçamentos de texto.** Os testes afetados passam; o único vermelho é o invariante de A1.
