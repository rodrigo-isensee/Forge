---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: 8b25e2598df682aee5e5438625fe2c22ac826e2f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.797 (passos do dono para proteger a develop, E14.792)

Diff lido: `git diff f5c014d9..8b25e259` (`docs/protecao-de-branch.md:82` a `:139`, fragmento do changelog). Só documento; o PR ainda não existe, então a suíte inteira fica para o CI do PR (este parecer não afirma CI verde; cita o PQ do autor, E14.792, conferido no histórico do pedido às 17:57).

## Gatilhos
Gatilhos: CI/CD (proteção de branch no servidor: ruleset da `develop` e da `main`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que o ponto do brief pedia, conferido por leitura (GET) no próprio dia:

- **O estado descrito bate com o lido** (`docs/protecao-de-branch.md:83`). Ruleset 26701749: alvos `refs/heads/develop` e `refs/heads/main`, `enforcement: active`, `bypass_actors: []`, uma regra só (`required_status_checks` com `bateria`, `bateria (python 3.14)` e `catraca`, todos com `integration_id` 15368, `strict` e `do_not_enforce_on_create` falsos). Ruleset 25432260: alvos `homolog` e `main`, com `pull_request`, `required_status_checks`, `non_fast_forward` e `deletion`. A lacuna descrita (develop sem `deletion` nem `non_fast_forward`) é real.
- **O PUT não perde os checks exigidos** (`docs/protecao-de-branch.md:98` a `:118`). Extraí o corpo do documento e comparei com o GET: `required_status_checks` idêntico ao atual (contextos, `integration_id` e parâmetros), `name`, `target`, `conditions`, `enforcement` e `bypass_actors` idênticos; as regras finais são `required_status_checks`, `deletion` e `non_fast_forward`. O texto avisa que o PUT substitui a lista inteira e manda usar a lista relida se tiver mudado (`:85`).
- **A conferência é só leitura e cobre o que importa** (`docs/protecao-de-branch.md:129` a `:130`): `rules/branches/develop` com os três tipos e os três checks, `bypass_actors: []` e `enforcement: active` no ruleset, e a `main` relida (ela já tinha as duas regras pelo 25432260; somar a mesma regra de dois rulesets não afrouxa nada).
- **A reversão funciona** (`docs/protecao-de-branch.md:132` a `:139`). Os oito campos de leitura que o texto manda tirar (`id`, `node_id`, `created_at`, `updated_at`, `current_user_can_bypass`, `source`, `source_type`, `_links`) são exatamente os que o GET traz além do corpo do PUT; a cópia vem do passo 1, antes da mudança. O efeito colateral está dito: sem bypass, nem o dono nem o bot reescrevem a `develop`; conserto por PR de reversão. Nenhum fluxo do time depende de force push ou de apagar a `develop` (o pre-push e a `R-VERIFY` já os barram do lado do cliente; a regra nova os barra no servidor).
- **Nada foi aplicado pelo time.** O `updated_at` do 26701749 segue em 24/11, anterior à branch; o diff só toca documento e changelog; o texto diz que só o dono aplica (`R-CONFORMIDADE`) e usa `<dono>/<repo>` (neutro, `R-NEUTRO`).
- Na tela (`:87` a `:90`), **Restrict deletions** e **Block force pushes** são os nomes da interface para `deletion` e `non_fast_forward`, e a instrução manda não tocar nos checks nem na bypass list.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, GET dos dois rulesets pela API do GitHub (só leitura) e comparação do corpo do PUT com o estado lido por um script local da biblioteca padrão. Nenhuma varredura de segredo se aplica (sem segredo no diff).
