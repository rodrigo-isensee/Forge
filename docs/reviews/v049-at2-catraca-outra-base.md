---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 5999cc34c37afffc6d6d9c03ed882e4aaab037ed
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2663), PR 1573, revalidação da volta 1 (AT2-CATRACA-OUTRA-BASE)

Revalidação (H3, R-REVIEW) no head `5999cc34`. Li só o delta do `forge-check parecer delta docs/reviews/v049-at2-catraca-outra-base.md`, intervalo `b4631c85..5999cc34`, sem o que veio da base. No domínio estão `bin/forge-fechar`, `changelog.d/v049-at2-catraca-outra-base.md`, `tests/mutantes/v049-at2-catraca-outra-base.json`, `tests/test_fechar.py`, `tests/test_fechar_auto_merge.py` e `tests/test_fechar_checks_do_head.py`. Entram os commits `5c4d0299` e `930aa9c5` (fix com o mesmo título), o merge da `origin/develop` `3c870693` e `5999cc34`.

## Parecer
Aprovado. Os três achados da 1.ª rodada estão fechados.

- **A1, fechado.** Em `bin/forge-fechar:1283-1285`, o passo 6 com prova agora lê `commits/<sha>/pulls`. Se algum PR de número diferente de `pr_n` aparece ali, em qualquer estado que a API devolver, o passo para e nomeia esse PR. Se a leitura falha, ele também para. É a correção da segurança (A1), que sigo sem refazer. A falha é fechada e trava só o próprio PR. Na API real, só leitura, `commits/5999cc34…/pulls` devolve só `1573 develop open`. Logo, o caso comum não recusa à toa. O comentário de `bin/forge-fechar:1280-1282` e o fragmento de changelog dizem o que a guarda prova.
- **A2, fechado.** O falso de `actions/runs` em `tests/test_fechar.py` aplica o `--jq` do script a rodadas fictícias (`rodadas.json`), com o `pull_requests[]` como a API o devolve. Os testes novos de `FecharCheckDeOutraRodada` cobrem cinco casos:
  - a rodada de outra base que lista o PR A (o CA2);
  - outro PR fechado, de número maior ou menor;
  - só o próprio PR, que mescla;
  - rodada de dispatch ou de workflow alheio;
  - falha da leitura dos PRs.
- **Falso de pulls com padrão `[]`.** A API real sempre traz o próprio PR, e o falso, sem `pulls.json`, devolve `[]`. Isso não afrouxa nada. O filtro do próprio número tem teste com o próprio PR em `pulls.json` (`test_so_o_proprio_pr_no_sha_e_a_rodada_dele_mescla`), e os mutantes que trocam esse filtro (o que recusa sempre e o que só conta número maior) caem. Os casos com outro PR também escrevem `pulls.json`. O falso confere o caminho exato por regex ancorada e exige `--jq`, o que atende ao item 12 do checklist. Os filtros de leitura de check-runs em `test_fechar_auto_merge.py` e `test_fechar_checks_do_head.py` agora pedem `/check-runs?` e seguem contando só essa leitura (item 11).
- **A3, fechado.** A guarda de `pr_n` e da base em `bin/forge-fechar:1277` está declarada como `equivalente`, com o motivo: o passo 3 já validou os dois.
- **Mutantes.** `tests/mutantes/v049-at2-catraca-outra-base.json` tem 13 mutantes, dentro do limite de 3 a 16 por spec. Cada guarda nova tem o seu: a recusa, a leitura que falha, o filtro do próprio número (duas trocas) e o sha da leitura. Os ids não repetem os de outras specs do pedido. O CI rodou a spec (`mutação (specs do diff)`, verde). No local rodei `tests.test_fechar_checks_do_head` e `tests.test_fechar_auto_merge`: 34 testes, OK.
- **Tamanho.** O delta em `bin/forge-fechar` tem 7 linhas a mais e 1 a menos. O total do item segue abaixo do teto do H1, num comportamento só.
- **Merge da develop.** `3c870693` entra pela base, e o delta exclui o que veio dela. O `forge-check pr --previo` confere o alcance.

Observação, sem achado: `commits/<sha>/pulls` também lista um PR empilhado cujo histórico contenha o head. Nesse caso o fechamento recusa e nomeia o outro PR. É falha fechada, coerente com o cartão.

- ci: 5999cc34c37afffc6d6d9c03ed882e4aaab037ed verde
Todos os checks do head estão verdes ou pulados, fora `bateria (espera parecer)`, que espera os pareceres.
