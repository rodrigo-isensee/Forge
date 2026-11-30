---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 51180c2407f1f6c05a12d8c43cbf4726e97b3785
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.493, PR #1020, delta da volta 1)

Delta lido: `forge-check parecer delta docs/reviews/v048-seg-recomendado-fontes.md`, intervalo `6ac0e921..51180c24`. No domínio: `agents/security-engineer.md`, `changelog.d/v048-seg-recomendado-fontes.md`, `docs/regras/R-SEGURANCA.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md` e `tests/test_achado_teto_doc.py`. A 1.ª rodada fica no git (6b836a30).

- ci: 51180c2407f1f6c05a12d8c43cbf4726e97b3785 verde

## Sondas

## Parecer
Aprovado. Os três achados da 1.ª rodada foram resolvidos, sem subir nenhum teto:

- A1 resolvido. Em `docs/regras/R-SEGURANCA.md:15`, a frase longa virou três. A suíte parte 3/5 (`test_metricas_texto`) está verde no head. `tests/config.json` fica fora do diff, então nenhum teto subiu.
- A2 resolvido. Em `agents/security-engineer.md:17`, o formato e os limites da linha de achado passam a ser apontados pelo modelo, e a condição do não explorável cita `R-SEGURANCA` em vez de repeti-la. A suíte parte 5/5 (`test_orcamento_instrucao`) está verde no head.
- A3 resolvido. `skills/briefs-e-conferencia/autor-ate-o-merge.md:10` agora diz "volta já aberta por qualquer motivo" e lista outro portão, bloqueante da própria segurança, CI e conflito, como pede a decisão C. O teste novo `test_a_volta_aberta_vale_por_qualquer_motivo` exige o texto novo e a ausência do antigo ("já sai por outro portão"). Item 11 do checklist: o alvo do teste de ausência foi relido.
- A4 da segurança, na parte de texto: as três fontes usam a marca literal `não explorável:` com as próprias palavras. `test_os_textos_nao_copiam_a_frase_um_do_outro` segue no arquivo e a regra continua citada pelo ID.
- `python3 -m unittest tests.test_achado_teto_doc` passou localmente: 12 testes OK. Não há guarda de código no delta, então não há mutante a declarar. O fragmento de changelog cita E14.465.
- Os dois itens que viram cartão não estão neste delta, como manda o brief: o A3 da segurança em `docs/security/_modelo.md` e o aviso de máquina no `brief gerar --volta`.
