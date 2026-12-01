---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-readme-regras-teto
commit: 833ff5656ec28062f211d5e2a49d9d99ee20ec18
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (R-WIP cita as tarefas pesadas pela carga e memória), 1.ª rodada

Review E14.1094 do PR #1105 no head 833ff565, só o diff contra a `develop` (base 37048f5a): `docs/regras/README.md` (1 linha do `R-WIP`), `tests/config.json` (1 trecho de `invariantes`) e o fragmento `changelog.d/v048-readme-regras-teto.md`. Sem código; o teto H1 não se aplica.

- ci: 833ff5656ec28062f211d5e2a49d9d99ee20ec18 verde

## CI e testes
`gh pr checks 1105` no head 833ff565: suíte 1/10 a 10/10, instalação, verificações longas, passos, python 3.14, teto de pulados e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. À mão, só o que o diff toca: `test_jarvis_nucleo.py` (47 testes, orçamento do núcleo e a linha do `R-WIP`) e `test_forge.py -k test_trechos_obrigatorios` (a invariante nova casa no README) verdes. Sem guarda de código no diff, sem mutante a declarar.

## Checklist (regras de leitura que alcançam o diff)
- Faz o que o cartão pede (pedido, linha de 29/11 02:40: o README ainda dizia "uma por vez"): troca "as tarefas pesadas uma por vez" por "as tarefas pesadas pela carga e memória" na lista do `R-TETO` inteiro do `R-WIP`, nada além.
- Bate com o comportamento em vigor na `develop`: #1005 (`hooks/pesado.py`, admissão por carga e `MemAvailable`, `FOLGA_GB`) e #1040 (o `pesado` espera a vez e segue, sem recusa; `docs/hooks.md`). Bate com a decisão do dono de 28/11 07:56 (sem limite fixo de quantidade; a pesada espera pela memória livre e pela carga e segue quando libera).
- Troca da invariante: o trecho novo mantém o prefixo inteiro (teto de agentes, worktrees uma por instância com disco livre); só o fim muda, e o que sai é exatamente o dever "uma por vez" que a decisão do dono retirou. As outras invariantes do mesmo arquivo (`sem folga no teto, a fila espera`, o teto de agentes do `R-TETO`, a proporção do teto ÷ 3, `worktree: <nome>`) seguem iguais. O título do PR traz `[afrouxa-regra: ...]` com o motivo, como `R-CONTRIB` pede.
- Fragmento de changelog em `### Corrigido`, sem editar o `CHANGELOG.md`. Neutralidade (`R-NEUTRO`): nada de projeto no texto.
- Commits: três, Conventional Commits em português, coerentes (texto, ajuste ao orçamento do núcleo, fragmento).

## Achados
- A1 (recomendado) docs/regras/R-TETO.md:16 · A fonte única da regra ainda diz "tarefas pesadas uma de cada vez" (protegida em tests/config.json:494), contra o R-WIP novo, o hook pesado (#1005, #1040) e a decisão de 28/11 07:56. Cartão: alinhar o R-TETO com afrouxa-regra próprio.

## Parecer
Aprovado. O texto novo do `R-WIP` segue o comportamento do `pesado` na `develop` e a decisão do dono, e a troca da invariante tira só a frase velha. A1 é anterior ao diff (o `R-TETO.md` ficou com "uma de cada vez" desde #1040) e fora do cartão: vira cartão depois do merge.
