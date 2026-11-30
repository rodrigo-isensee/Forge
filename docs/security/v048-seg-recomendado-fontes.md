---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 51180c2407f1f6c05a12d8c43cbf4726e97b3785
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1020, E14.495, volta 1 por delta)

Gatilhos: controles do Forge (`docs/regras/`).

Delta lido: `forge-check parecer delta` de 6ac0e921 a 51180c24. No domínio: `docs/regras/R-SEGURANCA.md`, `agents/security-engineer.md` e `skills/briefs-e-conferencia/autor-ate-o-merge.md`, os três relidos inteiros no trecho tocado. Fora do domínio: `tests/test_achado_teto_doc.py` e o fragmento do changelog, lidos como apoio.

- ci: 51180c2407f1f6c05a12d8c43cbf4726e97b3785 verde

## Achados anteriores
- A1 (bloqueante): resolvido. A frase de `R-SEGURANCA.md:15` virou três e o teto não subiu. `test_metricas_texto` passa local e no CI (suíte 3/5).
- A2 (bloqueante): resolvido. O agente cabe no teto sem subi-lo; `test_orcamento_instrucao` passa (suíte 5/5). O formato da linha de achado saiu do agente e ficou no modelo. Os limites que saíram (300 caracteres; reprovado exige um bloqueante) estão em `docs/security/_modelo.md:15` e a máquina os confere (`bin/forge-check`, `TETO_DO_ACHADO`): nenhum controle ficou mais fraco.
- A3 (recomendado, `docs/security/_modelo.md:19`): fora deste PR, porque o hook dá esse caminho só à segurança. Vira cartão da segurança, junto com a cópia em `templates/projeto/docs/security/_modelo.md` (essa cópia tem outro dono). Não conta como falta.
- A4 (recomendado): a parte de texto está resolvida. A marca literal `não explorável:`, no começo do texto do achado, aparece nas três fontes, e `RecomendadoNaoExploravel` testa isso. O aviso de máquina em `brief gerar --volta` vira cartão do autor.

Conferido no delta: a marca não cala o achado explorável. A regra mantém que o bloqueante pede `explorável: S<n>`, e a exceção vale só para a recomendação que o revisor abre com `não explorável:`. Em `autor-ate-o-merge.md`, a volta já aberta passou a valer por qualquer motivo (outro portão, bloqueante da própria segurança, CI ou conflito). Isso amplia o caso em que o recomendado é corrigido antes do merge, o lado seguro. As invariantes de `tests/config.json` seguem verdes no CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do delta, mais `tests.test_achado_teto_doc` e as duas guardas de tamanho, rodados local (14 testes, OK). Faltaram no ambiente gitleaks, semgrep, zizmor, actionlint e osv-scanner. Num delta só de texto e teste, a falta não muda o resultado; fica registrada como lacuna.
