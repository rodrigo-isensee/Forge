---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · PR 1011, HOOK-PROPRIA-COPIA (E14.475, revalidação da volta 1)

Head revisado `d9d1d73bf09d030d34d0aa9c4258c4b444c810ce`; head da 1.ª rodada `82868c68f774bd8dca26f59ee0c55a1d682dd0d1`. Commits da volta: 898e6a9b (fix) e d9d1d73b (docs); o merge 4d6cdae6 da `develop` fica fora.

## Delta lido
- `forge-check parecer delta docs/reviews/v048-faixa-conformidade.md`: intervalo `82868c68..d9d1d73b`, sem o que veio da base (develop). No domínio: `hooks/conformidade.py`, `docs/melhoria/faixa-conformidade.md`, `tests/mutantes/v048-faixa-conformidade.json`, `tests/test_conformidade_pareceres.py`, `tests/test_hooks.py` e 4 fixtures novas (`propria-copia-ligacao-raiz-bloqueia`, `-papel-no-meio-bloqueia`, `-papel-no-slug-libera`, `-papel-vazio-bloqueia`). Li só esse delta.
- As linhas de `tests/test_hooks.py` sobre `aviso` do hook `parecer` e o `frozenset()` do `analisar` vieram da develop pelo merge (o delta da ferramenta as lista por estarem no arquivo); a parte da volta é o `links` do fixture (`repositorio`).

## Ferramentas (citadas, sem refazer)
- ci: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce verde
- run 46287395416 (CI, `headSha` d9d1d73b, `success`): suíte 1/5 a 5/5, bateria, instalação, teto de pulados e árvore já provada verdes; catraca 46287395409 verde no mesmo SHA.
- teste do item: `python3 -m unittest tests.test_conformidade_pareceres.PropriaCopia` OK (1 teste, 14 fixtures: 8 de recusa e 6 de liberação).
- mutantes: `bin/forge-mutante tests/mutantes/v048-faixa-conformidade.json --processos 1` em d9d1d73b: M1, M6, M2, M3, M4, M5, M7 e M8 morreram (hooks/conformidade.py:4909, 4910, 4912, 4944, 4946, 4950, 4946, 4946).

## Leitura
- A1 da 1.ª rodada (meu, e o A1 e as sondas S1 e S2 da segurança): a regex vira `-<papel>(?:-[0-9]+)?$` com `papel and` antes. É a âncora certa para o nome do `forge-copia` (`nome_unico`: `<branch-sem-prefixo>-<papel>`, depois `-2`, `-3`; o clone D2 usa a branch `d2`, logo `d2-<papel>`). Sonda de leitura com `forge:tech-lead`: `v048-x-tech-lead`, `-tech-lead-4`, `-tech-lead-12` e `d2-tech-lead` liberam; `v048-tech-lead-fix-qa-engineer`, `-tech-lead-d2`, `-tech-lead-` e `v048-x-lead` recusam. Sem falso positivo para a cópia do próprio agente com sufixo, e esta revisão roda na cópia `v048-faixa-conformidade-tech-lead-4`.
- `-d2` saiu da docstring: o `forge-copia` não gera esse sufixo, então nenhum nome real deixa de casar.
- Papel vazio (`forge:` ou `agent_type` vazio) não casa, pelo `papel and`; `None` vira o texto `None`, que o `forge-copia` não gera (ele só aceita `[a-z0-9][a-z0-9-]*`). Coberto pela fixture `papel-vazio` e pelo M8.
- Ligação simbólica para a raiz: a fixture nova prova a recusa pelo `realpath`; o suporte `links` em `test_hooks.Fixture.repositorio` é pequeno e está documentado no cabeçalho do formato.
- Guardas: as três trocas na linha 4946 (M4, M7, M8) têm mutante cada e morrem só pelo teste de comportamento; o arquivo tem 8 mutantes, no limite.
- Limite que vi, sem gatilho hoje: um papel que fosse sufixo de outro depois do hífen (`lead` diante de `tech-lead`) casaria a cópia do outro. Nenhum par assim existe entre os agentes de `agents/` e dos stacks, então não é achado.
- Teto H1: o código da volta são 2 linhas de `hooks/conformidade.py` e 2 de `test_hooks.py`; o resto é teste e doc.

## Sondas

## Parecer
Aprovado. A âncora no fim do nome fecha o A1 sem falso positivo para a própria cópia numerada, o papel vazio não casa mais e a ligação para a raiz tem fixture. Os 8 mutantes morrem e o CI do head está verde.
