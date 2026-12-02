---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-proximo-etapa-4-digitos
commit: 567e42d5f745cf8a959ab394bef4faa1d1114bb7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1126, E14.1246, 1ª rodada)

Diff lido: `8f47a949..567e42d5`, com `bin/forge-check` (`ETAPA_DO_BRIEF`, a mensagem do `--etapa` e a ajuda), `tests/test_proximo.py`, `tests/mutantes/v048-proximo-etapa-4-digitos.json` e o fragmento do changelog. Fora do diff, li os dois consumidores da forma, `item_na_marca` (`bin/forge-check:9067-9078`) e `cmd_proximo` (`:9229-9250`), e também `ids_do_texto` (`:8391`).

## Gatilhos
Gatilhos: controle do Forge (a forma que valida o `--etapa` do `proximo` e o `Cobre:` do brief).

## Resumo
- ci: 567e42d5f745cf8a959ab394bef4faa1d1114bb7 verde. Os runs CI 46782881708, Catraca 46782881753, Espera 46782881829 e Obsoletas 46782881761 têm `headSha` igual ao head e `success`, e as suítes 1/10 a 10/10 passaram. Em `gh pr checks 1126` só ficam pendentes `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
- Injeção: a mudança só alarga a contagem (`\d{1,3}` vira `\d{1,5}` no `<m>`, `bin/forge-check:9063`). A classe de caracteres continua a mesma: `E`, dígitos, `.` e no máximo uma letra minúscula. A validação segue por `re.fullmatch` (`:9071`, `:9238`). O valor aceito não vai a shell nem a caminho: só entra em comparação por igualdade (`x[0] == etapa` em `:9243`, `cobre in ids` em `:9076`) e em linha de saída. A linha de erro passa por `nome_seguro(sem_controle(...))` (`:9239`) e o resto por `sem_controle` (`:9269`). Não usa o valor para montar regex.
- Colisão: o vínculo entre etapas é por igualdade de ID inteiro, sem prefixo. Ao extrair as etapas da citação, `ids_do_texto` (`:8391`) separa `E2.123`, `E2.1235` e `E2.12345` como IDs distintos (sonda abaixo). Assim, um brief com `Cobre: E2.1235` não cobre `E2.123` e o inverso também não vale. As etapas do pedido já eram lidas com `\d+` (`ETAPA_DO_PEDIDO`, `:8269`), então a forma nova só alcança o que o pedido já podia declarar.
- A forma inválida continua barrada. Sondei `re.fullmatch` com `E1.123456`, `E1.1234\n`, `E1.1;rm -rf /`, `E1.1$(id)`, `E1.1/../x`, `E1.1 ` (espaço no fim), `E1000.1`, `e1.1`, `E1.1ab` e `E1.-1`, e todas foram recusadas. Os testes `test_etapa_fora_da_forma_ou_do_pedido_rc_2` e `test_cobre_com_4_digitos_no_m_acha_o_brief_do_item` (6 dígitos no `Cobre:`) cobrem o mesmo, e o mutante M2 (`\d{1,6}`) os derruba.
- Testes: rodei `tests.test_proximo` na cópia de revisão, 26 testes OK.

## Achados

## Sondas

## Detalhe dos achados
Observação sem caminho de ataque, que não bloqueia e não é desta mudança: `\d` em `str` também casa dígito Unicode, e `E1.١٢٣٤` passa na forma. Isso já valia com `\d{1,3}`. O valor só serve para comparar por igualdade e para imprimir sem caractere de controle, então não leva a nada além de "fora do `## Etapas`".

## Riscos aceitos e ferramentas
Nenhum risco aceito. As ferramentas de varredura de segredos e de SAST não estão no PATH desta estação (lacuna registrada). Fiz revisão manual, rodei os testes novos e sondei a regex e `ids_do_texto`.
