---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-prepush
commit: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 pendentes do pre-push (PR 1337, E1.1047)

CI do head, lido em `gh pr checks 1337`: tudo pass fora `suíte (python 3.12, parte 2/10)` e `bateria` (esta depende da parte 2). A parte 2 caiu em `test_semaforo_rodada.SemaforoDaRodada.test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera` (`0.00036 not greater than or equal to 3`), teste de tempo que o diff não alcança (só specs JSON, fixture e changelog). Por isso a linha `ci:` não está gravada: o CI do head não está verde e este parecer não a afirma. Ela entra quando o run do envio dos pareceres fechar verde.

- ci: 2f53d794be93a58a064f57d3cd5a9f901c3b4f26 verde via 3e3d8f007631649ad438ab15f8d59cc6e21ac5a1

Diff contra a base (b0916f1d): `tests/mutantes/lote-m8-hook.json` (M6), `tests/mutantes/z075-prepush-relogio.json` (M1, M2), `tests/mutantes/prepush-projeto-trava-2.json` (M8, M9), `tests/fixtures/mutantes-pendentes.txt` (29 para 24 linhas, as 5 removidas são exatamente essas) e o fragmento de changelog. Os hooks não mudam; classe T, sem guarda nova, sem linha de guarda mudada.

## Achados
- A1 (recomendado) tests/mutantes/lote-m8-hook.json:1 · O mutante do plano com `python3 -I` em .githooks/pre-push:587 sobrevive no head e na base b0916f1d; fora do diff, divida antiga do teste test_modulo_falso_em_bin_nao_decide_o_plano_nem_a_execucao. Vira cartão.
- A2 (recomendado) tests/mutantes/z075-prepush-relogio.json:1 · O mutante do dono do .duracoes em .githooks/pre-push:632 não teve veredito aqui: o teste pula (chown para outro uid falha por EINVAL no sandbox). Âncora conferida (1 ocorrência); a prova da morte fica para onde há root com chown.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1041: as 5 specs ancoradas com `de` único na fonte | `tests.test_forge_mutante.ConferirTodas` (10 testes; inclui a conferência de toda spec contra a fonte, fora as pendentes, nos dois sentidos) | âncora com 0 ou 2+ ocorrências; pendente que já confere | passou (10 OK) |
| As 5 linhas saem da lista de pendentes | mesmo teste (`pendentes - achados` vazio) | linha que sobra na lista | passou |
| Os mutantes ancorados morrem no head | `bin/forge-mutante` das 3 specs | mutante sobrevivente | M6 morreu (.githooks/pre-push:272), M1 morreu (:632), M8 e M9 morreram (templates/projeto/.githooks/pre-push:280); M2 sem veredito (A2) |
| Contagem do `de` na fonte | script local sobre as 3 specs | unicidade | 16 mutantes das 3 specs, todos com 1 ocorrência |

## Cenários e resultado real
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_mutante.ConferirTodas`: Ran 10 tests, OK.
- `bin/forge-mutante tests/mutantes/lote-m8-hook.json` (head 2f53d794): M6 morreu, M9 sobreviveu, M10 morreu, M12 morreu. M9 repetido com `--ids M9` no head e com `--rev b0916f1d` na base: sobreviveu nos dois (A1, anterior ao diff).
- `bin/forge-mutante tests/mutantes/z075-prepush-relogio.json`: M1 morreu, M2 sem veredito (teste declarado pulado), M3, M4, M5, M6 morreram.
- `bin/forge-mutante tests/mutantes/prepush-projeto-trava-2.json`: M8, M9, M10, M12 morreram; M7 e M11 equivalentes declarados.
- A primeira rodada foi recusada por carga acima do teto (load1/nproc 1.00); repetida quando a máquina baixou, sem contorno.
- Vermelho antes do verde: não se aplica, não há teste nem comportamento novo; a prova é a spec que passou a conferir com a fonte e os mutantes que morrem.
- Suíte inteira: só no CI do PR.
