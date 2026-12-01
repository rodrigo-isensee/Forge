---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: c499f5491ab45aed00a4f4796a3b055014645125
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.953, PR 1082, revalidação do delta c499f54)

Revalidação delta (H3): li só `forge-check parecer delta docs/reviews/v048-recibo-contador-hook.md`, intervalo 8371f3b7..c499f549, domínio código e testes: `tests/test_hook_recibo.py` (teste novo do registro `user` meta em inglês no turno) e `tests/mutantes/v048-recibo-contador-hook-4.json` (M33). Fora do delta, por pedido do brief, julguei a mudança em `tests/test_hooks.py::Hooks.test_hooks_json`, que a catraca acusa como afrouxada.

## Achados
- A2 (recomendado) hooks/ordens_teto.py:20 · fora do delta, segue da 1ª rodada: a recusa e a emenda "ordens em vigor" da ADR 0003 item 3 ainda descrevem o corte; vira cartão de documentação depois do merge
- A3 (recomendado) tests/test_hooks.py:4576 · fora do delta, segue da 1ª rodada: o nome test_acima_do_teto_corta_e_avisa afirma o contrário do que o teste prova; vira cartão depois do merge

## Verificação
- ci: c499f5491ab45aed00a4f4796a3b055014645125 verde
- `gh pr checks 1082` no head c499f549 (run 46573753082, headSha c499f549, conclusão success): suíte 1/5 a 5/5, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada, catraca (conferência) e pareceres verdes; `catraca` vermelha só pelo `afrouxa-regra` em `test_hooks_json` (abaixo), fora da linha ci por regra.
- Testes do diff, rodados aqui: `tests.test_hook_recibo` (36, OK); `tests.test_hooks -k hooks_json -k recibo` (4, OK).
- Mutante: `bin/forge-mutante --processos 1 --ids M33` na spec `-4`: `M33 · morreu · hooks/recibo.py:91`. O delta não muda guarda de código (só teste e spec).

## A mudança em test_hooks_json
`tests/test_hooks.py:1555` acrescenta só `recibo.py` ao conjunto do `Stop`; o do `SessionStart` fica igual, e nenhum outro evento ou hook entra. `hooks/hooks.json:352` registra o `recibo.py` só no grupo do `Stop` ao lado do `decisao`. O `recibo` não escreve no stdout: a volta é o `bloquear` do `_comum` (stderr e saída 2, o mesmo caminho do `meta`, que já estava na lista), sem `additionalContext` nem `decision`, e cala com `stop_hook_active`, então volta uma vez. O teste ainda ganha uma asserção nova (`tests/test_hooks.py:1558`, sem `print(` no `recibo.py`), como a do `meta`. É o hook pedido pelo dono (ordem de 2026-11-30 20:28, E14.854: "a ferramenta checa no fim de cada fala sua [...] a fala que falhar volta uma vez") e não abre outra porta; o rótulo `afrouxa-regra` é do dono.

## Parecer
Aprovado. O teste novo fecha o bloqueante do QA na linha 91: um registro `user` meta em inglês dentro do turno não entra nos textos medidos, e o M33 (`if True` no filtro de `assistant`) morre por ele. A2 e A3 seguem recomendados.
