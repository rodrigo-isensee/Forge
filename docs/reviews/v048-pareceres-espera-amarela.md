---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.521, 1ª rodada)

Revisado: `dd5bbbeb..3d77cc5c` (tests/catraca.py `volta_do_autor` e o chamador em `pareceres_que_nao_aprovam`, tests/test_catraca.py, tests/mutantes/v048-pareceres-espera-amarela.json, M2/M5/M9 de tests/mutantes/v048-bateria-pareceres-amarela.json, docs/protecao-de-branch.md, fragmento).

- ci: 3d77cc5cef8668d23c86444efb9dcb363b1cf6c9 vermelho (run 46298151182: "suíte (python 3.12, parte 5/5)" e "bateria" em failure)

## Achados
- A1 (bloqueante) tests/test_catraca.py:4938 · CI do Revisar-sha vermelho: o README.md citado no teste novo quebra test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece ("README.md: 2 linhas, a lista diz 1"); troque por caminho já listado ou atualize a lista da guarda.

## Sondas
- S1 · python3 -m unittest tests.test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece no 3d77cc5c · espera: OK · obtido: FAILED, "(a) tests/test_catraca.py · README.md: 2 linhas, a lista diz 1"

## Parecer
Reprovado só pelo A1 (defeito provado pelo CI e reproduzido localmente; R-REVIEW, PARECER-LE-O-CI). A lógica está correta e no escopo de E14.491; com o A1 corrigido, a volta é só de teste.

Conferido:
- Um comportamento, cerca de 25 linhas de código em tests/catraca.py (dentro do teto H1). A decisão usa só o `commit:` (regex `COMMIT`, sem chegar ao git como opção) e o git (`rev-parse`, `merge-base --is-ancestor`, `log --no-merges ... ^<base efetiva>`), como pede o pedido; a condição antiga pelo texto do veredito sai inteira e a isenção na spec diz o motivo.
- Reprovado do head revisado não vira espera: `commit:` igual ao head (40 ou abreviado) dá `log` vazio e `any()` falso (`test_reprovado_que_cita_o_head_sai_1`); os commits de parecer depois dele tocam só os livres do pedido (pareceres, quadro, `achados-recorrentes.md`, fragmento do pedido) e não contam (E5 morre por `test_parecer_reprovado_e_defeito_sai_1` e `test_reprovado_do_codigo_de_agora_segue_1`); `commit:` fora da história, só merge da base e falha do git saem rc 1 (E2 a E4, M9). Único caso de borda é o par commit e revert, já registrado como A2 (recomendado) no parecer de segurança; concordo com a severidade, porque espera não libera o merge.
- Asserção mudada em `tests/test_catraca.py:4848` (`chamadas` de `assertTrue` para `== []`): justificada. O caminho que chamava `arquivos_divergentes` (o `veredito_do_parecer` com o parecer forçado a aprovado) saiu do código; o teste segue útil, porque o M9 realinhado (sem o `^base`) morre por ele (o commit de `docs/da-base.md` da develop contaria como volta). Não afrouxa: o veredito e o `so_espera` falso continuam afirmados.
- Mutantes: E1 a E7 morreram (rev 3d77cc5cef86, 1 processo); M2, M5 e M9 realinhados morreram; `forge-mutante --cobertura --base dd5bbbeb` rc 0, toda guarda mudada coberta ou isenta. Testes afetados: `tests.test_catraca.EsperaNaoEVermelho` 38 OK localmente.
- Docs (`docs/protecao-de-branch.md`) e fragmento descrevem o comportamento entregue.
