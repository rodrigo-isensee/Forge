---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-ancestral-pareceres
commit: 87409a672c88d914dd1ee9a8e30aa63f858c9e58
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1262, ENTREGA-REVALIDACAO-HEAD-DE-PARECER, E1.581)

Gatilhos: controle do Forge (conferência da entrega em `bin/forge-check`), parecer de portão como prova.

Lido: o diff `d2dd4dd2..87409a67` (`bin/forge-check`, `bin/forge-testes`, `tests/test_entrega_ancestral_pareceres.py`, mutantes); CI do `87409a67` verde (suíte 1-10, bateria, instalação, catraca da conferência, lidos em `gh pr checks 1262` e nas check-runs do sha). Os 14 testes novos passam no head; 5 caem na base (o efeito pedido), os 9 ataques do corpo do PR seguem fora nas duas (a força deles vem dos mutantes M1-M8, que rodam no CI).

## Achados
- A1 (bloqueante) bin/forge-check:4212 · O isento novo (`ancorado and parecer_sobre_o_codigo`) não tem a guarda E50.6 (A4) do `parecer_mesclado_na_volta` (linha 3976): o autor da volta com o papel do portão (o hook o deixa gravar a pasta) grava o parecer depois de X e a entrega de codigo o aceita sem registro (S1).

## Sondas
- S1 · brief de codigo de forge:tech-lead; X; commit só do parecer de review com commit: X aprovado; review selado com Revisar-sha X; entrega --etapa codigo · espera: fora (parecer não conferido ou superado), rc 1, como na base · obtido: ok (anexo do portão), rc 0

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:4211-4212` (o `or ancorado and parecer_sobre_o_codigo(...)`) e `bin/forge-check:3948-3956` (`parecer_sobre_o_codigo`, só forma do git). Caminho de ataque: o código da volta é do mesmo papel que grava o parecer de um portão (tech-lead autor e a pasta de review, devops-engineer autor e `docs/devops/`, security-engineer autor e `docs/security/`); o hook `conformidade` libera a pasta para esse papel, então a barreira por caminho não separa a instância autora da revisora. Depois que o Jarvis sela o brief do portão com `Revisar-sha: X`, a instância autora commita só o parecer (`commit: X`, aprovado) e a `entrega --etapa codigo` (e a de qa) o dá como anexo do portão e grava `entrega conferida <head>`; na base o M2 o recusava. É a mesma brecha que o E50.6 (A4 da segurança, `docs/security/v0479-entrega-parecer-mesclado.md`) fechou no `parecer_mesclado_na_volta`. Severidade: média (precisa de um agente autor fora do processo, mas forja uma prova de portão sem quem revisa). Correção mínima: no isento novo, a mesma condição da linha 3976: com `autores_da_volta(...)` vazio (falha fechada) ou com `PAPEL_DO_BRIEF_DO_PARECER[tipo]` nele, só vale com `parecer_trazido(raiz, ultimos, head, nome)`; teste: a S1 como caso de `tests/test_entrega_ancestral_pareceres.py` (fora no head corrigido), mais um mutante que tira a guarda. Esforço: P. Dono: o autor do PR (E1.568).

Perguntas do brief, respondidas pela leitura e pelas sondas:
- Parecer ancorado num head antigo: só sai do M2 se todo commit de `X..head` é só de parecer, sem merge (`so_pareceres_depois`); com código depois do X antigo, segue fora (`test_codigo_depois_dos_pareceres_segue_fora`). Deixa de exigir o registro de autoria, sim, e a barreira passa a ser o hook por caminho (como já é no E50.1); por isso o A1.
- Parecer de outro commit: o `commit:` precisa ser um `Revisar-sha:` selado do portão (`parecer_ancorado`) e igual ao X da cadeia (`test_parecer_sobre_commit_que_nao_e_x_segue_fora`, `test_parecer_sobre_commit_fora_da_branch_segue_fora`). O `x` vai ao git só depois do `ancorado` (sha40 selado), sem injeção de opção.
- Parecer de outra branch: o `branch:` do frontmatter tem de ser o da branch; trazido por merge depois de X, o `so_pareceres_depois` recusa o merge; antes de X, o `rev-list --full-history Base-sha..X -- nome` acha o commit do outro ramo que o criou.
- Commit só de parecer gravado pelo autor depois de X: o git não distingue; com autor de outro papel, o hook barra a pasta (S2: na base fora, no head ok; aceito pelo mesmo critério do E50.1); com autor do papel do portão, é o A1.
- Entrega de portão (`Revisar-sha:` como Desde): só nas etapas de parecer, só com pareceres depois de X, e o `veredito_do_desde` o reconfere (`test_brief_de_codigo_com_revisar_sha_nao_encurta_o_intervalo`, `test_codigo_depois_de_x_conta_do_base_sha`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas rodadas localmente com o forge-check da base (`git archive d2dd4dd2`) e do head, sobre as fixtures de `tests/test_entrega_ancestral_pareceres.py`; nenhum mutante local, suíte só no CI.
