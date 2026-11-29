---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 4ce6a7870abfac9df050563574b532ee4c9aad3b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (volta parte só de brief selado; E14.400, voltas 1 e 2)

Revalidação por delta (G1.2) no head 4ce6a787 (PR #1013). A 1.ª rodada (head 7b748f75, reprovada por A1) fica no git.

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA` e anterior da volta do `R-BRIEF`), mapa do `bin/forge-testes`.

## Delta lido
- `forge-check parecer delta` dá `7b748f75..4ce6a787` sem o que veio da develop. No domínio estão `bin/forge-check` e `bin/forge-testes`.
- `bin/forge-testes`: a mudança da branch é uma linha (`git diff df4e8c64 4ce6a787`), `test_brief_volta_selada` entra em `FORGE_CHECK` (:168). Os trechos AFETADOS-LOCAIS que o delta também mostra vieram da develop pelo merge df4e8c64 e ficam fora desta revisão.
- `bin/forge-check:4902`: `voltas_da_branch` conta pelo nome entre os selos do pedido e lê só os primeiros 4096 bytes do cabeçalho. O sha256 continua exigido só do anterior em `gerar_volta` (:4945). O rascunho nunca selado segue fora, porque o nome dele não tem selo.
- `bin/forge-check:5109`: `conferir_volta` reprova o anterior que não está selado e reaproveita `selos` na contagem (:5122).

## Revalidação
- A1 (bloqueante, o selado editado saía da contagem): fechado. `test_volta_selada_editada_segue_contando` é a S1 literal (selar a volta 1, acrescentar "\n", `gerar --volta` do v0) e espera rc 1 "já tem volta". A 2.ª metade de `test_selo_com_outro_sha_nao_vale` agora espera "já tem volta". O mutante M4 volta a exigir o sha na contagem e morre.
- A2 (recomendado, a conferência aceitava anterior sem selo): fechado. `test_conferencia_recusa_anterior_nunca_selado` é a S2 (tira o selo da volta 1 e confere a volta 2) e espera a reprovação "não é brief selado do pedido". O mutante M7 morre.
- Ainda vale o cartão fora do delta da 1.ª rodada, para depois do merge: um brief selado apagado sai da contagem.
- Abuso: `python3 -m unittest tests.test_brief_volta_selada` rodou 9 testes OK no clone de revisão. `forge-mutante tests/mutantes/v048-volta-selada.json` no 4ce6a7870abf matou M1, M2, M4, M5, M6 e M7.

## Parecer
- ci: 4ce6a7870abfac9df050563574b532ee4c9aad3b verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o `forge-check parecer delta`, o módulo de abuso, o `forge-mutante` e o `gh pr checks`. O delta não traz credencial, dependência nem workflow, então não precisei de ferramenta externa.
