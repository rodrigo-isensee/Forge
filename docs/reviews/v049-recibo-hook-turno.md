---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.521 e E1.663, PR 1219, hook recibo e o turno sem abertura do dono)

Instância diferente da do autor (E1.448 do QA, trecho do dono em 6d15e528, E1.511 do tech-lead). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `181afe19..6db7d7bd` (a `Base-sha` é o merge-base), três commits em Conventional Commits em português, um por mudança: `683dc8ca` (testes R1 a R4, guardas G1 a G6, spec M1 a M4, fragmento), `6d15e528` (trecho do dono em `hooks/recibo.py`), `6db7d7bd` (M25 a M28 repontados, isentas, teste G7).
- Código de produção: `hooks/recibo.py`, 12 linhas (+5/-7); dentro do teto H1, um comportamento (a fronteira do turno).
- Testes e specs: `tests/test_hook_recibo.py` (+71), `tests/mutantes/v049-recibo-turno-sem-abertura.json` (novo), `tests/mutantes/v048-recibo-contador-hook-4.json` (M25 a M28 e `isentas`).

## Desenho contra o código
- Opção A do desenho `docs/arquitetura/v049-recibo-hook-turno.md`: `fecha_fala` (`hooks/recibo.py:55-58`) aceita como fronteira só o registro `assistant` com texto e sem `tool_use`, seguido de registro que não é `assistant` nem traz `tool_result`, de qualquer tipo ou marca; `falhas` (`hooks/recibo.py:92`) corta o turno depois da última fronteira e nunca usa o último registro como fronteira (`registros[:-1]`), então a fala final do Stop fica sempre dentro do turno. `rodada` e `linha_do_contador` intocadas, como o desenho manda.
- O trecho do dono no arquivo travado é o que foi testado: as 4 linhas de `fecha_fala` e a linha `turno` em `6d15e528` são iguais, caractere a caractere, ao trecho da E1.471 (`v049-trechos-do-dono.md`, seção 1), testado verde na cópia da E1.471; `6db7d7bd` não toca `hooks/` (`git diff 6d15e528 6db7d7bd -- hooks` vazio), e o CI verde abaixo roda sobre essa fonte.
- Casos lidos contra o código: o isMeta das skills vem depois de `tool_use` e não fecha (o teste antigo do meio do turno segue); a mesma mensagem partida em dois registros `assistant` (texto, depois `tool_use`) não fecha (M26); o resultado de ferramenta logo depois de um texto não fecha (G5, M2); registro injetado entre texto e Agent só divide o turno para o lado mais estrito do recibo (G3), como o desenho registra em "Contras".
- Guardas do diff, um mutante por condição: tipo `assistant` (M25, morto pelo G7 novo), texto (M4), sem `tool_use` (M3), seguinte não `assistant` (M26), seguinte sem `tool_result` (M2), a forma do seguinte (M27), o corte do turno (M28) e o retorno à condição antiga "sem marca is*" (M1, derruba R1 a R4). As 2 condições do `abre_turno` removido estão em `isentas` com motivo.

## Checklist
1. Pedido: faz o que a E1.448 e a E1.511 pedem; nem mais, nem menos. O corpus da forma real, que o desenho deixa ao dono, não veio (A4).
2. Regras: `hooks/` alterado só pelo commit do dono; o time não editou arquivo travado. `R-NEUTRO` ok no diff; fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados. Afrouxa: não; o recibo segue obrigatório antes de todo Agent do turno.
3. Legível: `fecha_fala` é curta, com docstring que diz a regra; o docstring do módulo ficou com a frase antiga (A2).
4. Erros: lista vazia ou de um registro dá `default=0` (o turno é a rodada inteira, a medida de antes); erro interno segue no `executar`.
7. Testes: R1 a R4 cobrem as três formas do sintoma (isMeta, outra sessão, fila); G1 a G7 provam que nada afrouxa.
9. Commits limpos, mensagens claras.
11/12. Sem teste de ausência sobre alvo mudado; sem falso de `git`/`gh`.

## Verificações
- Teste afetado: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_hook_recibo` → `Ran 50 tests in 2.810s OK`.
- Mutantes: não rodados aqui (sem mutação nesta máquina); vale o relato do autor na E1.511 (M25 a M28 morrem) e o `test_forge_mutante.ConferirTodas` verde no CI (as âncoras `de` acham a fonte).
- ci da rodada 1: 6db7d7bd verde
- `gh pr checks 1219` no head 6db7d7bd (PR em rascunho): suíte 10/10, instalação, verificações longas, teto de pulados, passos, pareceres, catraca e conferência verdes; só `bateria (espera parecer)` pendente, a que depende dos pareceres.

## Revalidação E1.663 (delta 6db7d7bd..96e22ae2)
- `forge-check parecer delta docs/reviews/v049-recibo-hook-turno.md` → intervalo `6db7d7bd..96e22ae2`; delta lido: `hooks/recibo.py` 55-59 (`de_conversa`, novo), 62-64 (docstring de `fecha_fala`) e 100-102 (o corte do turno sobre os índices de `de_conversa`); `changelog.d/v049-recibo-hook-turno.md` 2; `tests/test_hook_recibo.py` 25-26 e 311-326 (S1 a S3); `tests/mutantes/v049-recibo-turno-sem-abertura.json` M5 a M7; `tests/mutantes/v048-recibo-contador-hook-4.json` o `de` do M28 e a isenta do `abre_turno` retirada. O resto fica como lido na rodada 1; critério o mesmo, sem `critério mudou:`.
- Código: `de_conversa` aceita `assistant`, `user` e `attachment` com `queued_command`; a precedência `a or (b and c and d)` está certa. `zip(conversa, conversa[1:])` nunca usa o último registro da conversa como fronteira (a fala final do Stop segue no turno, como antes com `registros[:-1]`) e `default=0` mantém a rodada inteira. `queue-operation` e `system` deixam de fechar a fala, o que só estreita o turno para o lado mais estrito do recibo (S1 a S3). O trecho em `hooks/` é do dono; o rótulo afrouxa-regra é dele e não entra no veredito.
- Mutantes, lidos contra os testes: M5 (sem `user`) tira o aviso da conversa e o `test_turno_aberto_pelo_aviso_e_medido` cala onde espera volta; M6 (sem `queued_command`) junta o agente sem recibo de antes da fila e o `test_r4_aviso_na_fila_abre_turno` volta onde espera calar; M7 (`if True]`) faz a `queue-operation` fechar a fala e o S1 cala. O `de` do M28 aponta a linha nova. A isenta retirada citava `any(MARCA.match(...))`, que não existe mais na fonte: sai certa.
- Achados da rodada 1: A1 fechado em 635cc31e (o fragmento descreve a fronteira na fala final). A2, A3 e A4 seguem abertos e recomendados: o docstring do módulo (linha 5) e o `MARCA` sem uso (linha 28) não mudaram, e as sondas S1 a S3 entraram como teste unitário, não como corpus em `tests/hooks/recibo/` com a forma real do aviso.
- Defeito novo no delta: nenhum.
- Teste afetado: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_hook_recibo` → `Ran 53 tests in 3.267s OK`; âncoras das specs: `python3 -m unittest tests.test_forge_mutante.ConferirTodas` → `Ran 10 tests in 3.718s OK`. Mutação não rodada aqui (vale o CI).
- ci: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94 verde
- `gh pr checks 1219` no head 96e22ae2: suíte 10/10, instalação, verificações longas, teto de pulados, passos, pareceres, catraca e conferência verdes; só `bateria (espera parecer)` pendente, a que depende dos pareceres.

## Achados
- A2 (recomendado) hooks/recibo.py:5 · o docstring do módulo ainda diz "o aviso de agente abre turno"; o desenho pede atualizá-lo para a fronteira pela fala final. Arquivo travado: trecho do dono.
- A3 (recomendado) hooks/recibo.py:28 · `MARCA` ficou sem uso no hook, só o `para` do M1 da spec nova o cita; com o regex escrito no `para`, a linha sai (trecho do dono junto da spec).
- A4 (recomendado) tests/hooks/recibo/turno-agente-sem-recibo-de-outro-turno-passa.json:1 · o corpus com a forma real do aviso (aviso-com-marca-abre-turno.json, do desenho) não veio; o critério de reversão (1) depende dele: cartão para o dono gravar a forma sanitizada.

## Parecer
Aprovado. O código faz o desenho A, o trecho do dono é o testado, o tamanho cabe no teto e cada condição nova tem mutante e teste do ramo de falha. Na E1.663, o delta fecha o A1 e não traz defeito novo; A2 a A4 seguem recomendados e viram cartão depois do merge, nas ideias (`R-REVIEW`).
