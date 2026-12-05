---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.521, PR 1219, hook recibo e o turno sem abertura do dono)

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
- ci: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff verde
- `gh pr checks 1219` no head 6db7d7bd (PR em rascunho): suíte 10/10, instalação, verificações longas, teto de pulados, passos, pareceres, catraca e conferência verdes; só `bateria (espera parecer)` pendente, a que depende dos pareceres.

## Achados
- A1 (recomendado) changelog.d/v049-recibo-hook-turno.md:2 · o fragmento diz "à espera do patch de hooks/recibo.py", mas o patch entrou (6d15e528); a release levaria o texto velho ao CHANGELOG: descrever a correção (o turno começa na última fala final, qualquer registro seguinte).
- A2 (recomendado) hooks/recibo.py:5 · o docstring do módulo ainda diz "o aviso de agente abre turno"; o desenho pede atualizá-lo para a fronteira pela fala final. Arquivo travado: trecho do dono.
- A3 (recomendado) hooks/recibo.py:28 · `MARCA` ficou sem uso no hook, só o `para` do M1 da spec nova o cita; com o regex escrito no `para`, a linha sai (trecho do dono junto da spec).
- A4 (recomendado) tests/hooks/recibo/turno-agente-sem-recibo-de-outro-turno-passa.json:1 · o corpus com a forma real do aviso (aviso-com-marca-abre-turno.json, do desenho) não veio; o critério de reversão (1) depende dele: cartão para o dono gravar a forma sanitizada.

## Parecer
Aprovado. O código faz o desenho A, o trecho do dono é o testado, o tamanho cabe no teto e cada condição nova tem mutante e teste do ramo de falha. A1 a A4 são recomendados e viram cartão depois do merge, nas ideias (`R-REVIEW`).
