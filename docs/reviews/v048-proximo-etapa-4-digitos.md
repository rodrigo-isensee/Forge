---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-proximo-etapa-4-digitos
commit: 567e42d5f745cf8a959ab394bef4faa1d1114bb7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1126, E14.1244, 1ª rodada)

Diff contra a `develop` (Base-sha 8f47a949): `bin/forge-check` (3 linhas: `ETAPA_DO_BRIEF`, mensagem de erro do `--etapa`, `--help`), `tests/test_proximo.py`, `tests/mutantes/v048-proximo-etapa-4-digitos.json` e o fragmento em `changelog.d/`. O commit de merge da `develop` entra uma vez, antes do pedido de merge (`R-FLUXO`). Tamanho por item: 3 linhas de código, um comportamento (H1).

- ci: 567e42d5f745cf8a959ab394bef4faa1d1114bb7 verde (run CI 46782881708: suíte 10/10, bateria passos, verificações longas, python 3.14, instalação, todos success)

## Conferido
- Troca de valor esperado em `test_etapa_fora_da_forma_ou_do_pedido_rc_2`: `E1.1234` virou `E1.123456`. O motivo do corpo do PR se sustenta: 4 dígitos no `<m>` passou a ser a forma válida pedida, e o exemplo inválido precisa passar do teto novo (5). A cobertura não caiu: entraram `E1000.1` (4 dígitos no `<n>`), `E1.` (sem `<m>`) e `E1.1234\n` (quebra de linha), e a asserção ficou mais estrita (mensagem inteira em vez de "fora da forma").
- Forma inválida continua barrada: a guarda segue por `re.fullmatch` com teto fixo (`bin/forge-check:9238` e `:9071`, `item_na_marca`); `fullmatch` recusa o `\n` final. Os casos `E1`, `E1.1;rm`, `e1.1`, `E1.123456`, `E1000.1`, `E1.` e `E1.1234\n` saem com rc 2 e uma linha; no `Cobre:`, `E2.123456` deixa de achar o brief do item. Não há outro padrão de etapa com teto de 3 no `<m>` em `bin/forge-check` (grep).
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-proximo-etapa-4-digitos.json` no head: `M1 · morreu · bin/forge-check:9063` e `M2 · morreu · bin/forge-check:9063`. M1 (volta a 3) é morto pelos testes de 4 e 5 dígitos; M2 (deixa passar 6) pelo `E1.123456` e pelo `Cobre:` com 6. `bin/forge-mutante --cobertura --base 8f47a949…` sem guarda descoberta.
- Testes afetados: `python3 -m unittest tests.test_proximo`: 26 testes OK.
- Regras de leitura do `docs/engineering/praticas.md` que alcançam o diff: nomes e duplicação (a constante única serve `--etapa` e `Cobre:`), regras com ID; sem achado. Segurança fica com o parecer do `security-engineer` (`R-SEGURANCA`).

## Sondas

## Parecer
Aprovado. A mudança faz o que a etapa pede (1 a 5 dígitos no `<m>` do `--etapa` e do `Cobre:`), mantém a guarda por `fullmatch` com teto fixo e só dígitos no que entra no comando, e cada linha de guarda mudada tem mutante declarado e morto. Observação sem achado: o corpo do PR marca o pedido do rótulo `afrouxa-regra` e também diz "sem afrouxamento real (catraca)"; a decisão do rótulo é do dono, no merge.
