---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-comandos-gh-dica
commit: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.933, PR 1315, cartão J1, GH-DICA-EVENT-LISTEN, fatia de texto)

Diff revisado: `436483d2..4cfa21b4`, 1 commit, 4 arquivos (`skills/qa-testing/comandos.md` +8, `tests/test_comandos_gh_dica.py` +88, `bin/forge-testes` +2/-1, fragmento em `changelog.d/`). Sem guarda nova nem mutante a declarar: a mudança de código é uma tupla do `MAPA`.

## Achados
- A1 (recomendado) skills/qa-testing/comandos.md:63 · "o erro real volta pelo rc, não pelo stderr": a mensagem do erro sai no stderr e some com o 2>/dev/null (sonda: PR inexistente, rc=1, texto GraphQL só no stderr). Dizer que, com rc diferente de 0, se repete sem o redirecionamento para ler o motivo.
- A2 (recomendado) skills/qa-testing/comandos.md:61 · "nenhuma flag nem variável a desliga" vale para o gh 2.106.0 (sondado com GH_PROMPT_DISABLED, NO_COLOR, GH_NO_UPDATE_NOTIFIER e stdin fora de tty); citar a versão para a frase não envelhecer calada.

## Sondas

## Parecer
Aprovado no head `4cfa21b4`.

- ci: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f verde

O que conferi, pelo brief:
- **O texto bate com a ferramenta** (gh 2.106.0, PR 1315): `gh pr view --json state --jq .state` imprime a dica no stderr e o estado limpo no stdout; `gh pr checks`, `gh pr list` e `gh run list` saem sem nada no stderr. `gh pr view --help` e `gh help environment` não trazem chave que desligue a dica. O `gh pr create` não foi sondado (criaria um PR); a orientação de não calar o stderr dele vale de qualquer modo.
- **Calar o stderr não esconde o que a receita precisa ler:** com PR inexistente, rc=1 e nada no stdout; os laços da skill `esperar-estado` decidem só pelo rc (`|| { fim=erro; ...}`), e o teste novo confere que as chamadas `$(gh pr view ...)` dos dois arquivos já redirecionam. O motivo do erro some (A1), o que pesa só no diagnóstico, não na decisão do laço.
- **O mapa não tira nada de outro módulo:** o `forge-testes` usa o primeiro padrão que casa (`bin/forge-testes:387-390`). Antes, `comandos.md` caía na linha genérica de `skills/(...|qa-testing)/.*` (`CONTEUDO` + `test_comando_pronto`); a linha nova, posta antes dela, traz `CONTEUDO` + `test_comando_pronto` + `test_comandos_gh_dica`, superconjunto. A linha de `skills/esperar-estado/.*` só ganhou um módulo. Os outros leitores de `comandos.md` (`test_forge`) já estão no `CONTEUDO`.
- **Teste:** lê só texto, com casos do ramo ruim (stderr do create calado, `2>/dev/null` sem `--json`, flag inventada, seção sem a forma, título errado) e piso de 2 chamadas no `esperar-estado`. Rodados um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_comandos_gh_dica` OK, `tests.test_comando_pronto` OK, `tests.test_testes_tocados` 219 testes OK (1 pulado). O `--listar` pede a suíte completa por o diff tocar o mapa; ela fica no CI.
- **Tamanho (H1):** 2 linhas de código fora testes e documentação; um comportamento.
- **Commit:** Conventional Commit em português, com a etapa; fragmento de changelog presente, `CHANGELOG.md` intocado.
- **CI:** run 47953026036 do `4cfa21b4` concluído com todos os jobs em success (suíte 10/10, bateria, instalação); os runs de `7810c8ad` e `3afb0984` trazem só os pareceres de QA e segurança (`docs/qa/`, `docs/security/`).

Os dois achados são recomendados: não devolvem e viram cartão depois do merge (`R-REVIEW`).
