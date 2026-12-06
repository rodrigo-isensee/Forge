---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-revalidacao
commit: 76d5ccb6eca8122a22360943594fc537c71ba2a6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.642, PR 1267, conferência da entrega na revalidação)

Sou uma instância diferente da autora (a entrega foi a E1.632, tech-lead-349). Este review corre em paralelo com o QA (E1.643) e a segurança (E1.644), no mesmo head.

## Escopo lido
- Diff `3f49d844..76d5ccb6`, três commits em Conventional Commits, em português: `09e1e891` (o conserto), `4e4fa572` (a isenção da guarda do sha) e `76d5ccb6` (o teste do Base-sha do E1.568 com o `Revisar-sha:` fora da branch).
- `bin/forge-check`: 22 linhas a mais e 10 a menos, só na conferência da entrega. São o `revisar_vale_como_desde` novo (`:3948`), o `parecer_sobre_o_codigo` (`:3955`), a chamada dele (`:4224`) e a do Desde do portão (`:12097`). Fica dentro do teto H1, e é um comportamento só.
- Testes: `tests/test_entrega_ancestral_pareceres.py` (2 renomeados, 10 novos), a spec nova `tests/mutantes/v049-entrega-revalidacao.json` (R1 a R7) e a spec do E1.568 (`v049-entrega-ancestral-pareceres.json`), de onde saem M1, M2, M4, M5 e M8.
- O fragmento `changelog.d/v049-entrega-revalidacao.md`.

## Checklist
1. **Pedido.** Cumpre os dois casos da E1.632.
   - **Caso 1.** A entrega do portão conta do `Revisar-sha:` X quando há commit depois dele e X não fica atrás da conferida. Os commits do autor até X saem do escopo do portão. O código depois de X segue no escopo, e a conferida não grava (`test_codigo_depois_de_x_segue_no_escopo_do_portao`).
   - **Caso 2.** Na entrega de código, o parecer ancorado segue anexo do portão nos dois cenários: com a volta do autor em cima e com a rodada anterior do mesmo portão antes de X.
   - Não faz nem mais nem menos do que o cartão pede.
2. **Regras.**
   - A exceção à fila de `bin/forge-check` é decisão do dono de 19:59. O PR 1255 (`melhoria/v049-selar-premissas`, head `d0f021ee`) muda só `:10313-10444`, a validação do brief, sem tocar em nenhuma das 3 funções deste PR. O `git merge-tree --write-tree` entre os dois heads sai sem conflito.
   - O texto do PR traz o critério de reversão.
   - O `CHANGELOG.md` e a versão ficaram intocados, e o fragmento está em `changelog.d/` (`R-CONTRIB`).
   - `R-NEUTRO`: ok.
   - O rótulo `afrouxa-regra` é do dono e ainda não está no PR (`R-CONFORMIDADE`). Por isso a `catraca (espera rótulo)` está pendente, e isso não reprova este parecer.
3. **Legibilidade.** As duas docstrings dizem o intervalo e a falha fechada. O `revisar_vale_como_desde` é uma expressão só, nomeada pelo que decide.
4. **Entradas e erros.**
   - O `COMMIT.match(x)` impede que texto do frontmatter chegue ao git como opção. Ele está isento como equivalente porque o chamador já exige o parecer ancorado, e o motivo procede.
   - O `Revisar-sha:` vem de `REVISAR_SHA`, que só aceita sha40 (`:3178`).
   - Git que falha conta como "não vale" nos dois `rev-list`.
   - X fora da história do head ou atrás da conferida não vira Desde. Com isso, a janela nunca recua para trazer uma volta já conferida de volta ao escopo do portão.
7. **Testes.**
   - Os 4 testes que caem na develop cobrem os casos 1 e 2, a segunda rodada e o intervalo a partir de X.
   - Os 6 de ataque (A1 a A3) cobrem o reprovado apagado, o reprovado trocado depois da volta, o parecer sem brief selado do papel, o papel autor da volta, o código disfarçado no commit do parecer e o parecer gravado pelo autor junto do código antes de X.
   - Os testes do ramo de falha são de comportamento (subprocesso com `-I`), não leem o texto da fonte.
   - `test_codigo_depois_dos_pareceres_segue_fora` virou `test_volta_depois_dos_pareceres_mantem_o_anexo`. A inversão do assert é o comportamento decidido na E1.632, não um teste afrouxado.
9. **Commits e guardas.**
   - Os commits estão limpos.
   - As 7 linhas de guarda mudadas têm um mutante cada (R1 a R7). O `de` de cada um casa exatamente uma vez no head. M3, M6 e M7 da spec do E1.568 seguem casando uma vez.
   - Sobre o M1, ver A1.
11. **Testes de ausência.** Relidos o `assertNotIn('"bin/app"', ...)` e o `assertNotIn("parecer não conferido", ...)`. Os dois textos ainda são os que a conferência imprime (`FORA_REVIEW` e `escopo: fora do declarado no brief`), e cada um tem um teste irmão que afirma a presença no ramo contrário.

## Verificações
- ci: 76d5ccb6eca8122a22360943594fc537c71ba2a6 verde

`gh pr checks 1267` no head `76d5ccb6`:
- Runs: 47583170628 (bateria e suíte) e 47583170602 (catraca).
- Em `pass`: suíte 1 a 10, instalação, verificações longas, passos, python 3.14, teto de pulados, árvore já provada, `bateria (pareceres)`, `catraca (conferência)` e `catraca (conferência verde, falta rótulo)`.
- Pendentes: só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.
- Não rerrodei o SHA.

Testes afetados, um por vez:
- `python3 -m unittest tests.test_entrega_ancestral_pareceres`: 26 testes, OK.
- `python3 -m unittest tests.test_revisar_sha`: 4 testes, OK.

Mutantes: o brief veda a mutação local e manda os mutantes ao CI. O run do head não traz saída da mutação das specs (o log da catraca e o da bateria não as listam), então não há saída de mutante da spec do E1.568 a citar. Conferi só que os `de` casam no head e li cada mutante removido contra o código.

## Achados
- A1 (recomendado) bin/forge-check:3934 · O M1 saiu da spec do E1.568 "porque a linha mudou", mas o `if not e_ancestral(raiz, x, head):` está intocado e sem mutante; o comentário de :3964 depende dele e o test_parecer_sobre_commit_fora_da_branch_segue_fora o mata. Devolva o M1 à spec.

## Sondas

## Parecer
Aprovado. O diff conserta os dois casos do cartão dentro do teto, só na conferência da entrega, e cada guarda mudada tem mutante e teste de comportamento do ramo de falha. Os ataques A1 a A3 seguem fechados. Não há conflito com o trecho do PR 1255. O CI do Revisar-sha está verde fora os dois checks que esperam o parecer e o rótulo do dono.

A1 é recomendado: o teste que mata o M1 continua na suíte, e só a declaração dele na spec se perdeu. A1 vira cartão depois do merge. Remover o M2 procede: com o único chamador, o intervalo `x..sha` nunca é vazio.
