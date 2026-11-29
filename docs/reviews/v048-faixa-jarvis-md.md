---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-jarvis-md
commit: 9bd5888fbaecef1e6ebdc982929ab59e2205eee3
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.344, PR 1010, 1ª rodada no head 9bd5888f)

Escopo lido: `git diff 31ddb406..9bd5888f` (Base-sha do brief): `agents/jarvis.md`, `tests/test_jarvis_nucleo.py`, `docs/melhoria/faixa-jarvis-md.md`, `changelog.d/v048-faixa-jarvis-md.md`. Item SEGURANCA-RECOMENDADO-NAO-EXPLORAVEL (decisão C do dono, 2026-11-28 11:47, gravada em `docs/pedidos/v0481.md`).

## Verificação
- ci: vermelho no 9bd5888fbaecef1e6ebdc982929ab59e2205eee3 (run 46255398937, job "suíte (python 3.12, parte 3/5)" falhou em `test_forge.AntiDuplicacao.test_regra_so_na_fonte`); bateria, instalação, catraca e partes 2, 4 e 5 da suíte verdes.
- Reproduzido à mão: `python3 -m unittest tests.test_forge.AntiDuplicacao.test_regra_so_na_fonte` · FAILED (failures=1), alvo `docs/melhoria/faixa-jarvis-md.md` contra `R-SEGURANCA.md`.
- Teste do diff: `python3 -m unittest tests.test_jarvis_nucleo` · 46 testes, OK.
- Mutante à mão: tirar "(o não explorável sem outra volta vira cartão)" do passo 6 de `agents/jarvis.md` deixa `test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` vermelho (morto).
- Base: o merge-base da branch é `31ddb406`, a ponta atual de `origin/develop`; a branch está sobre a develop atual.
- Decisão C: "vai junto se a volta já existir por outro motivo; se for a única, vira cartão e não segura o item". O texto novo do passo 6 ("o de segurança volta (o não explorável sem outra volta vira cartão)") bate com ela.
- Frase tirada: "os três portões numa volta única" segue em `agents/tech-lead.md:20` e no invariante de `agents/tech-lead.md` em `tests/config.json:379` (com o porquê em `tests/config.json:948`); nenhum teste nem invariante a exigia em `agents/jarvis.md`.
- Rótulo: `agents/jarvis.md` é protegido; o título do PR traz `[afrouxa-regra: ...]`, e o rótulo é do dono.

## Achados
- A1 (bloqueante) docs/melhoria/faixa-jarvis-md.md:12 · copia a frase de R-SEGURANCA entre aspas; o CI do head falha em AntiDuplicacao.test_regra_so_na_fonte (suíte parte 3/5, reproduzido à mão). Cite só o ID e a linha (`docs/regras/R-SEGURANCA.md:17`), sem o texto.
- A2 (recomendado) docs/regras/R-SEGURANCA.md:17 · depois deste PR, a regra diz que a recomendação volta sempre, e o passo 6 do jarvis.md diz que a não explorável sem outra volta vira cartão; o E13.39 está só no Histórico do v048, sem etapa. Abrir cartão para alinhar a regra, o autor-ate-o-merge.md e o security-engineer.md.

## Sondas

## Parecer
Reprovado pelo A1: defeito provado, o CI do head está vermelho por cópia de texto de regra num doc novo (`R-REVIEW`, duplicação proibida pelo teste AntiDuplicacao). A correção é de uma linha, no doc de melhoria; o texto de `agents/jarvis.md`, o teste novo e o changelog estão corretos e dentro do pedido. O A2 é recomendado e vira cartão depois do merge.
