---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-dono-acima-regra-projeto
commit: 209238429f5e3129681d1bd0dc687ef06ed5c75a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.925, PR 1084, 1ª rodada no head 20923842)

Escopo: só o diff contra a develop (Base-sha 31fd608c), dois commits (2cc0aff0 e 20923842, E14.917, DECISAO-DONO-ACIMA-DA-REGRA-PROJETO): `docs/regras/R-DECISAO.md`, `skills/falar-com-o-dono/pergunta-pendente.md`, `tests/config.json`, `tests/test_decisao_dono_acima_projeto.py`, `tests/mutantes/v048-decisao-dono-acima.json`, `changelog.d/v048-decisao-dono-acima-regra-projeto.md`.

- ci: 209238429f5e3129681d1bd0dc687ef06ed5c75a verde

## Achados
- A1 (recomendado) skills/falar-com-o-dono/SKILL.md:23 · O ponteiro diz só "Pergunta pendente (Q2)"; a "Decisão óbvia" movida não aparece no rótulo, e quem lê a skill antes de perguntar não sabe que ela está lá. O forge_dono.py (D5) já barra a pergunta de porta única; sugestão: citar a Decisão óbvia no rótulo.
- A2 (recomendado) docs/regras/R-DECISAO.md:38 · A compactação trocou "cuja próxima ação é do usuário" por "à espera do usuário"; skills/kanban-scrum/SKILL.md:9 segue com a forma antiga. Mesmo sentido, mas o critério de entrada no painel fica dito de dois jeitos; sugestão: alinhar as duas fontes.
- A3 (recomendado) docs/regras/R-DECISAO.md:14 · A cláusula nova traz medida no PR (Como medir), mas não critério de reversão nem data de revisão própria (R-DECISAO item e); vale a da regra (2027-01-07). Sugestão: dizer no PR que a revisão é a da R-DECISAO e o que a reverte.

## Parecer
Aprovado. O item faz o que a E14.917 pede: a decisão explícita do dono vence a regra do projeto, gravada no pedido como exceção com data, e nunca regra com ID, `R-SEGURANCA` ou `R-MAIN` (R-DECISAO:14). Os dois trechos entram em `invariantes`, só acréscimo, com o destaque no título (`[invariante: ...]`).

Compactação conferida linha a linha contra a base: "Uma por vez", "Decisão ruim não passa calada", "Corte de escopo", "Teste de bloqueante", "Decisão só vale gravada", "Ordem ampla", os itens (b) a (e) e o painel mantêm cada obrigação (só muda a forma: "veja se... senão leve" vira "a que não... volta ao dono antes de cumprir"; "no máximo 1" vira "até 1"); nenhuma regra saiu. Os invariantes antigos da R-DECISAO seguem casando (CI verde).

Item movido: a "Decisão óbvia" está em `skills/falar-com-o-dono/pergunta-pendente.md:9`, alcançada por `agents/jarvis.md:14` e `:17` (leia `falar-com-o-dono/SKILL.md`) e pelo ponteiro em `SKILL.md:23-24`; a forma `decidido:` segue conferida pelo `.githooks/commit-msg` (`tests/test_decisor.py`) e a pergunta de porta única pelo `bin/forge_dono.py:147`. Continua lida e verificada; o rótulo do ponteiro fica como A1.

Verificadores rodados aqui: `tests.test_decisao_dono_acima_projeto` e `tests.test_jarvis_n_jar_a` verdes (4 testes); `bin/forge-mutante tests/mutantes/v048-decisao-dono-acima.json`: M1, M2 e M3 morreram; `bin/forge-mutante --cobertura --base 31fd608c` sem lacuna. Suíte inteira: CI do head verde (5 partes, catraca (conferência), instalação). Tamanho: 0 linhas de código (texto, teste e spec), dentro do H1.
