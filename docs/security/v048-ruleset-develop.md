---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: d1821aaf37695a73b0a349d266aa42ac4ec09f9a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.804 (volta 1 de E14.797, ruleset da develop, E14.792)

Delta lido: `forge-check parecer delta docs/security/v048-ruleset-develop.md` (intervalo `8b25e259..d1821aaf`; o que mudou depois do parecer anterior é `11728e47..d1821aaf`). No domínio: só `docs/protecao-de-branch.md:82` a `:87`. Fora do domínio, lido por citar as sondas: `tests/test_protecao_develop_ruleset.py`. O PR ainda não existe: a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde.

## Gatilhos
Gatilhos: CI/CD (proteção de branch no servidor: rulesets da `develop` e da `main`).

## Achados

## Sondas

## Detalhe dos achados
- **A1 (bloqueante, resolvido).** `docs/protecao-de-branch.md:83` a `:86` registra o estado lido (26701749 com `required_status_checks`, 28232670 com `deletion` e `non_fast_forward`, ambos com `bypass_actors` vazio; 25432260 em `homolog` e `main`; 27992073 de tags; 24947028 `disabled`) e retira o PUT. Conferi por GET agora: S1 (`rules/branches/develop`) obtém 26701749 `required_status_checks`, 28232670 `non_fast_forward` e `deletion`; S2 (`rulesets`) obtém os cinco rulesets com os nomes e estados que o texto dá; o 28232670 tem alvo só `refs/heads/develop` e o 26701749 `develop` e `main`, `updated_at` inalterado (24/11), nada aplicado pelo time.
- **A2 (bloqueante, resolvido).** A conferência e a reversão saíram junto com o PUT. `:87` nomeia o 28232670 como a proteção vigente e deixa desligá-lo ao dono (`R-CONFORMIDADE`).
- A3 do review fica como nota: com o passo retirado, `:86` já diz que mexer no 26701749 atingiria também a `main`.
- Teste novo `tests/test_protecao_develop_ruleset.py` (2 testes, rodei: OK): fixa os IDs e tipos de regra na seção e a ausência de `-X PUT`. É teste de texto; o estado real do servidor só se prova pelas sondas S1 e S2 (comentadas no teste), sem chamada de rede no CI, o que é o adequado (`R-CUSTO`, sem credencial no CI).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, GET pela API do GitHub (só leitura: lista de rulesets, 26701749, 28232670, `rules/branches/develop`), `python3 -m unittest` do teste novo. Sem segredo no delta.
