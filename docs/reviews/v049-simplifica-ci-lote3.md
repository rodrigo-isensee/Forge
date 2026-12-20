---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-ci-lote3
commit: 0c7acb32f5908126342c9d56ef5032a641bdd094
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (simplifica-ci-lote3, PR 1618, E1.3086)

## Escopo lido
Diff `4b9cdc023..0c7acb32` (2 commits, 3 arquivos, +10/-10): `docs/regras/R-REVIEW.md`, `skills/ci-cd/SKILL.md` e o fragmento `changelog.d/v049-simplifica-ci-lote3.md`. Nenhum código; sem guarda mudada, sem mutante a declarar.

## Parecer
Aprovado. Não há afrouxamento real.

`docs/regras/R-REVIEW.md`, frase a frase:
- O item "Outra instância revisa" foi fundido no primeiro bullet; a frase "a instância autora não revisa o próprio cartão" segue literal.
- "Gatilhos de segurança (`R-SEGURANCA`) ... em qualquer classe" virou "Gatilhos de `R-SEGURANCA` ... em toda classe": mesmo alcance.
- A frase nova "Diff que afrouxa leva o rótulo `afrouxa-regra`" não cria regra: repete o que `R-LIMITES` já exige e deixa claro que "segue sozinho" não dispensa o rótulo. Aperta a leitura, não a afrouxa.
- "o parecer vale" virou "vale" no mesmo bullet: sem mudança de sentido.
- Os 10 trechos de `invariantes` de `R-REVIEW.md` em `tests/config.json` seguem presentes no head (conferi um por um); o commit 0c7acb32 devolveu os que a versão anterior tinha tirado.

`skills/ci-cd/SKILL.md`:
- A seção "Simulação de merge" virou um ponteiro para `skills/qa-testing/comandos.md` ('Simulação de merge'). Lá estão os mesmos três passos, com o mesmo texto: refs remotas e `git fetch origin <base>`, `git merge --no-ff refs/remotes/origin/<base>` em cópia descartável e checagem contra essa base. O aviso de rc 0 sem refs remotas e a conferência por `git rev-parse` também estão lá, junto do comando pronto. Nada se perde. `skills/qa-testing/SKILL.md` já usa o mesmo ponteiro, e a fonte agora é uma só.
- A seção nova "Falha de CI" só ensina a ler as anotações do check-run por `gh api`. É leitura, sem custo (`R-CUSTO`).
- Os invariantes de `ci-cd/SKILL.md` (Actions, SHA, `pull_request_target`, `R-CUSTO`, `R-VERIFY`) não foram tocados.

Checklist: faz o que o item pede (esclarecer e tirar a duplicação), segue `R-REVIEW` e `R-NEUTRO`, e o fragmento do changelog está presente. Não há regra "ferramenta" alcançada além das que o CI roda.

- ci: 0c7acb32f5908126342c9d56ef5032a641bdd094 verde
`gh pr checks 1618` no head 0c7acb32: suíte 10/10, instalação, mutação, catraca (conferência) e bateria (passos, verificações longas) pass; só `bateria (espera parecer)` pendente, que espera este parecer.
