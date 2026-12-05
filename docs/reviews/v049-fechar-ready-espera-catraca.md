---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ready-espera-catraca
commit: 6772d1e5fb200b5f45f0be63904ab43febbaeeff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.370, PR 1207, classe C), rodada 2

Revalidação por delta (H3, `R-REVIEW`). A rodada 1 (aprovado no 7fcee75a) fica no git, no commit e5507869.

## Delta lido
`forge-check parecer delta docs/reviews/v049-fechar-ready-espera-catraca.md`: intervalo 7fcee75a..a773829d, sem o que veio da develop (merge 6772d1e5). No domínio: `bin/forge-fechar` (+3 no passo 6, :2451-2453), `tests/test_fechar_ready_espera_catraca.py` (gh falso com `na_leitura_<n>_<arquivo>` e 4 testes), `tests/test_fechar_rascunho.py` (filtro de `gh pr view` entre o pronto e o merge), `tests/mutantes/v049-fechar-ready-espera-catraca.json` (M8) e `tests/mutantes/v049-fechar-ready-espera-catraca-2.json` (M9). O commit a773829d só traz o parecer de segurança, fora do domínio.

## Conferência
- ci: 6772d1e5fb200b5f45f0be63904ab43febbaeeff verde
- detalhe do ci: runs CI, Catraca e Obsoletas em success; o descendente a773829d também verde no `gh pr checks 1207`, pendente só `bateria (espera parecer)` (rc 8).
- correção: depois de `esperar_catraca_do_pronto` (:2450), `ler_pr_antes_do_merge` (:2452) relê base (main e fora de `$alvo` param), fork, head e o número pelo nome, e `conferir_base_no_merge` (:2453) relê a develop no servidor; as duas antes de `mesclar_direto`. Reusa as funções que já rodam antes do pronto (:2443-2444), sem mecanismo novo; o `[ -n "$mesclado_por" ] ||` mantém o ramo do PR já MERGED igual à rodada 1.
- testes: os 4 casos da sonda S1 (base homolog, base main, 2.º PR do mesmo head, develop andou) mudam o estado na 2.ª leitura da catraca e afirmam rc 1, `merges() == []` e 2 leituras depois do pronto (parou depois da espera, não antes); nenhum lê a fonte. `tests.test_fechar_ready_espera_catraca` e `tests.test_fechar_rascunho`: 13 testes OK no head.
- `test_fechar_rascunho.py`: o filtro novo tira só `gh pr view` e segue exigindo que o próximo comando seja o `gh pr merge --match-head-commit <sha>`; não afrouxa o que o teste prova.
- guardas do diff, um mutante por linha: :2452 M8, :2453 M9. `bin/forge-mutante --processos 1 --ids M8` e `... -2.json`: M8 `morreu` (:2452), M9 `morreu` (:2453). `--cobertura --base 7fcee75a`: `não coberto: bin/forge-fechar` (shell, conferido por leitura).
- `shellcheck bin/forge-fechar`: rc 0.
- tamanho: 3 linhas de código no delta, um comportamento, dentro do H1.

## Achados
- A1 (recomendado) bin/forge-fechar:2033 · da rodada 1, segue aberto: o plano do --dry-run do passo 6 e o cabeçalho (:12-14) não citam a espera da catraca do pronto nem as releituras depois dela; vira cartão depois do merge.

## Parecer
Aprovado. O delta fecha o A1 da segurança com a menor mudança: as releituras do PR e da base que já existiam passam a rodar também depois da espera do pronto, e cada linha nova tem mutante que morre e teste de comportamento do ramo de falha. CI do Revisar-sha verde. O A1 deste parecer é texto de ajuda e vira cartão.
