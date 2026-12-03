---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-briefs
commit: 80c1f172edcf633068ed7ef064d0c2ba43e2e134
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, grupo A (PR 1134, E14.1337)

Primeira rodada, a única por ordem do dono (decisão de 2026-12-02 05:02 no pedido): RASCUNHO-POR-AGENTE (E14.1261), BRIEF-D2-CORPO-E-CAMINHO-LITERAL (E14.1262) e PREVIO-ACEITA-CI-DO-REVISADO (E14.1264), juntados em E14.1307. Li só o diff contra a develop (`81ac7f1a...80c1f172`).

- ci: 80c1f172edcf633068ed7ef064d0c2ba43e2e134 verde

`gh pr checks 1134` no `80c1f172`: as 10 partes da suíte, bateria (passos, pareceres, verificações longas, python 3.14, espera parecer), instalação, teto de pulados, árvore já provada e catraca (conferência) verdes. Só a `catraca` está vermelha, e ela espera o rótulo e os pareceres (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) bin/forge-check:5330 · o PQ do autor no brief de volta ainda usa `PROVAS_DO_PQ` (`${TMPDIR:-/tmp}/forge-mutantes.log`, nome comum); dois autores em volta ao mesmo tempo ainda sobrescrevem a prova um do outro. Passar `provas_do_pq(pedido_id, branch, papel)` também na volta, como no primeiro brief.

## Parecer
Aprovado.

- **Escopo e tamanho:** 61 linhas no `bin/forge-check` e 1 no `bin/forge-testes` (H1, dentro de 150), três comportamentos juntos por ordem do dono. Sem dependência nova. O fragmento `changelog.d/v048-grupo-a-briefs.md` cobre os três.
- **RASCUNHO-POR-AGENTE:** `provas_do_pq` (bin/forge-check:10456) monta um caminho literal por pedido, branch e papel. Um TMPDIR relativo ou fora da forma G-5 cai em `/tmp`, e um papel fora da forma vira `autor`. Os testes rodam com ambiente limpo e `python -I`. Ficou de fora só a volta (A1). O comentário na linha 3954 admite isso, então tratei como recomendado. Uma sonda pelo `hooks/conformidade.py` da branch mostrou que a conformidade aceita o `forge-check entrega` com `${TMPDIR:-/tmp}`. Por isso a volta não fica barrada: o risco é só a colisão de nomes.
- **BRIEF-D2-CORPO-E-CAMINHO-LITERAL:** `corpo_do_pr` passa pela forma da branch e pela do caminho. Se uma das duas falha, a linha fica com o marcador `PREENCHER`. Isso está testado com `x;rm -rf ~`, `a~1` e um HOME com espaço. `CorpoDoPrNoBrief` prova que a conformidade aceita a linha gerada e recusa a mesma linha com `$TMPDIR` (rc 2). `PENDENTE_ATE_O_PR` só entra quando `pr_da_branch` devolve `{}`. Sem `gh`, nada se afirma, como diz o teste `test_com_pr_ou_sem_gh_nada_fica_pendente`.
- **PREVIO-ACEITA-CI-DO-REVISADO:** `lido` junta as linhas `- ci:` direta e `via`. No `adiar`, ele só cala o aviso, e o caminho sem `adiar` segue lendo o CI do head (o merge continua exigindo tudo). A semântica de `sem_ci` não mudou: antes a linha `via` sobrescrevia depois, agora entra no `or`. Uma linha de outro sha não conta (`test_linha_de_outro_sha_nao_conta_como_leitura`).
- **Mutantes realinhados (6 specs, 9 ids):** mp1311 M10, ci-verde-2 M13 e M14, ci-descendente M8, g3 M4 e M5, g3-2 M15, z075 M3 e M4. Cada `de` acompanha a linha nova sem mudar a guarda, e todos morreram no `80c1f172`. O M8 virou `lido = ... or True`, que mata as duas saídas, e o teste dele (`test_cmd_pr_recusa_o_via_que_nao_descende`) segue matando.
- **Isenção de `leu_o_ci_via`:** é legítima. A condição apagada na base (`sem_ci = [] if leu_o_ci_via(...) else sem_ci`) foi absorvida pela linha 2452, coberta pelo PACR-M3 e pelo M8. O `forge-mutante --cobertura` aplica a isenção só à linha 2454 da base, e as isenções valem só para as specs do diff.
- **Verificadores rodados por mim no `80c1f172`:** os 12 testes novos estão verdes. `forge-mutante --cobertura --base 81ac7f1a` saiu com rc 0, com toda guarda coberta. Os 12 mutantes das três specs novas e os 9 realinhados morreram.
- **Commits:** seguem Conventional Commits em português. Os merges das três branches de item e um da develop (5b7f9e1c) entraram antes do review, e o merge-base é igual ao Base-sha.
