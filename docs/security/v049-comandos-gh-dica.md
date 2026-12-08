---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-comandos-gh-dica
commit: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, comandos sem a dica do gh (PR 1315, cartão J1)

Etapa E1.935 do pedido v049, 1ª rodada, no head `4cfa21b4`. O delta sobre a `develop` (`436483d2`) é um commit com 4 arquivos:
- `skills/qa-testing/comandos.md:59-65`, a seção nova "Ler o estado de um PR sem a dica";
- `tests/test_comandos_gh_dica.py`, um teste de texto novo;
- `bin/forge-testes:275,277`, o mapa;
- `changelog.d/v049-comandos-gh-dica.md`.

Gatilhos: controle do Forge (`bin/forge-testes`, mapa do teste dirigido do envio local).

## O mapa não tira nada do plano de outro módulo
O `MAPA` vale pela primeira regra que casa (`bin/forge-testes:387-390` e `:624`). Comparei a regra escolhida na base e no head para os 9188 arquivos versionados. Só 3 arquivos mudam de regra, e nenhum deles perde módulo:
- `skills/esperar-estado/SKILL.md` e `skills/esperar-estado/envio-longo.md` ganham `test_comandos_gh_dica`;
- `skills/qa-testing/comandos.md` ganha `test_comandos_gh_dica` e mantém `test_comando_pronto`, que antes vinha de `:278`.

A regra nova (`:277`) casa só esse caminho exato. Os outros arquivos de `skills/qa-testing/` continuam caindo em `:278`. Como o diff toca o mapa, o `forge-testes --listar` pede a suíte completa, e ela vale pelo CI.

## Calar o stderr não esconde o erro que a receita precisa ler
Conferi o comportamento no `gh` 2.106.0 da estação, só com leituras:
- `gh pr view` sobre a branch do PR imprime a dica do `gh event listen` no stderr (8 linhas) e sai com rc 0. `gh pr checks`, `gh pr list` e `gh run list` não a imprimem. Isso bate com `comandos.md:60-61`.
- `gh pr view` sobre uma branch que não existe, com `--json state --jq .state 2>/dev/null`, sai com rc 1 e não escreve nada no stdout. O erro chega pelo rc, como diz `comandos.md:63-64`.
- Com `GH_PROMPT_DISABLED`, `GH_NO_UPDATE_NOTIFIER` ou `GH_SPINNER_DISABLED`, a dica continua saindo, e o `--help` do `view` não traz flag que a desligue. O texto "nenhuma flag nem variável a desliga" se sustenta.
- A receita cala só o stderr da leitura com `--json`. O teste exige isso: ele recusa `2>/dev/null` sem `--json` e recusa o stderr calado no `gh pr create` (`comandos.md:65`). Assim, o URL e o erro do create continuam visíveis.

O motivo do erro (escopo, autenticação, PR inexistente) se perde com o stderr calado, mas o rc diferente de 0 continua marcando a falha. Os laços da `esperar-estado` saem com `fim=erro`, e o teste prende que as chamadas deles já redirecionam. Ninguém lê a dica como entrada, então não há caminho de ataque. O texto também não manda calar nada que carregue segredo nem decisão.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca `docs/security/aceites/`, `tests/config.json`, hooks nem workflow.

Rodei localmente neste head, um por vez com `FORGE_SUITE_PROCS=1`:
- `tests.test_comandos_gh_dica`: 8 testes, OK;
- `tests.test_comando_pronto`: 3 testes, OK;
- `tests.test_forge_testes`: 21 testes, OK;
- a comparação do mapa entre base e head, com script em pasta temporária;
- as leituras do `gh` descritas acima.

Lacuna: `gitleaks` está fora do PATH. O diff é só texto, teste e uma tupla do mapa, e a leitura direta não mostra token nem chave.

CI no head `4cfa21b4` (runs 47953026036 e 47953026028): as 10 partes da suíte, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `teto de pulados`, `instalação`, `árvore já provada na develop`, `catraca` e `catraca (conferência)` estão verdes. Só `bateria (espera parecer)` está pendente, como esperado antes deste parecer.

- ci: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f verde
