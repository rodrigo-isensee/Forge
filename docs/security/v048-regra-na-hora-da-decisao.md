---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-regra-na-hora-da-decisao
commit: 71c1f9965e91ae110f7b2862024afe1c858e6b22
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1005, PR #1093, 1ª rodada no head 71c1f996)

Gatilhos: regra com ID alterada (`docs/regras/R-DECISAO.md`), invariante novo em `tests/config.json`.

## Resumo
Li só o diff contra a develop (`origin/develop...71c1f996`, 5 arquivos). A regra nova (`docs/regras/R-DECISAO.md:24`, "a que muda regra vira PR na hora") só antecipa a abertura do PR. Ela não muda o caminho até o merge. Nada afrouxou, e o texto não abre caminho para mudar regra sem as revisões nem sem o rótulo do dono.

## Verificação
- **Nada afrouxou:** o único invariante tocado em `tests/config.json` é o de R-DECISAO, que ganha 1 trecho e não perde nenhum. As 4 frases protegidas antes continuam com o mesmo texto (`docs/regras/R-DECISAO.md:14`, `:34`, `:35`). As outras mudanças só mudam a redação. "usuário" vira "dono" em `:13`, `:17`, `:21` e `:38`, e o painel continua sendo o mesmo. "a retrospectiva" vira "a retro" em `:35`, e "a fala, literal," vira "a fala literal," em `:24`: o registro literal por `forge-check pedido fala --gravar` continua. Em `:38` sai a menção `(KANBAN.md)`, mas o caminho continua sendo `forge-check movimento`, então nenhum controle sai. O teto de `:14` (a decisão do dono "nunca mais que regra com ID, `R-SEGURANCA` ou `R-MAIN`") continua igual.
- **Sem atalho para mudar regra:** "vira PR" quer dizer abrir o PR, não fazer merge. O PR segue o fluxo de `docs/regras/R-FLUXO.md` e as três revisões no mesmo head (`docs/regras/R-REVIEW.md:13`). O rótulo `afrouxa-regra` continua sendo do dono na main e do time na develop só com as três revisões aprovadas (`docs/regras/R-LIMITES.md:54`). Rótulo, merge na main e exceção a regra continuam fora do que se pode delegar (`docs/regras/R-DECISAO.md:27`). A decisão ruim continua voltando ao dono antes de ser cumprida (`:16`). A frase nova não cita nenhuma dessas guardas, então não as dispensa.
- **Guarda da frase nova:** `tests/test_regra_na_hora_da_decisao.py:20` (rodei aqui: 1 teste, OK). Ela também está no invariante (`tests/config.json:703` e seguintes) e nos mutantes M1 e M2 (`tests/mutantes/v048-regra-na-hora-da-decisao.json`), que cobrem a frase saindo e "na hora" sendo trocado por "na próxima rodada".
- **CI:** o run 46601233885 (`headSha` 71c1f996) terminou com sucesso. O único check pendente é "bateria (espera parecer)", que espera este parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura estática do diff, `gh pr checks 1093`, `gh run view` e o teste novo. Não usei `gitleaks`, `zizmor` nem `actionlint`, porque o diff não toca segredo nem workflow.

- ci: 71c1f9965e91ae110f7b2862024afe1c858e6b22 verde
