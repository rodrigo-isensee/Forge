---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: 8b25e2598df682aee5e5438625fe2c22ac826e2f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.797 (passos do dono para proteger a develop, E14.792)

Diff lido: `git diff f5c014d9..8b25e259` (`docs/protecao-de-branch.md:82` a `:139`, fragmento do changelog). Só documento; o PR ainda não existe, então a suíte inteira fica para o CI do PR (este parecer não afirma CI verde).

Correção deste parecer: a primeira versão (commit `2a2f71b9`, enviado como `b2540d19`) aprovou lendo só os rulesets 26701749 e 25432260. A listagem de todos os rulesets do repositório mostra um terceiro que muda a premissa; o veredito passa a reprovado.

## Gatilhos
Gatilhos: CI/CD (proteção de branch no servidor: rulesets da `develop` e da `main`).

## Achados
- A1 (bloqueante) docs/protecao-de-branch.md:83 · Premissa falsa: a develop já tem deletion e non_fast_forward pelo ruleset 28232670 (develop-sem-envio-forcado-nem-apagar, ativo desde 27/11, bypass vazio); o texto diz que nada no servidor impede apagar ou reescrever. Registrar o estado lido e retirar o passo.
- A2 (bloqueante) docs/protecao-de-branch.md:132 · A reversão diz desfazer a proteção, mas a 28232670 segue valendo, e a conferência (:130) já passa antes do PUT, sem provar nada. Doc de controle que descreve errado a proteção vigente induz decisão errada do dono. Cai junto com o A1.

## Sondas
- S1 · gh api repos/<dono>/<repo>/rules/branches/develop (ruleset_id, type) · espera: só 26701749 required_status_checks, como diz :83 · obtido: 26701749 required_status_checks; 28232670 non_fast_forward; 28232670 deletion
- S2 · gh api repos/<dono>/<repo>/rulesets (id, name, enforcement) · espera: 26701749 e 25432260 os únicos ativos que tocam a develop · obtido: também 28232670 develop-sem-envio-forcado-nem-apagar active, alvo só refs/heads/develop

## Detalhe dos achados
- **A1.** Evidência: `docs/protecao-de-branch.md:83` e as sondas S1 e S2 (GET, só leitura, 30/11). Caminho de ataque: não há exploração nova (a develop já está protegida no servidor); o risco é de decisão: o documento de controle afirma uma lacuna inexistente, e quem o lê (dono, agentes) toma o estado da proteção por errado. Severidade: baixa. Correção mínima: trocar a seção pelo estado lido (26701749 com os checks, 28232670 com `deletion` e `non_fast_forward` na `develop`, 25432260 na `homolog` e `main`) e retirar os passos de PUT. Esforço: P. Dono: `devops-engineer`.
- **A2.** Evidência: `docs/protecao-de-branch.md:130` e `:132` a `:139`. Com o 28232670 ativo, a conferência passa já antes do PUT e a reversão do 26701749 não tira a proteção que diz tirar. Severidade: baixa. Correção mínima: some com a retirada do passo (A1); se a seção ficar, a conferência e a reversão têm de nomear o 28232670. Esforço: P. Dono: `devops-engineer`.
- Conferido e correto, para não refazer: o corpo do PUT bate campo a campo com o GET do 26701749 (checks, `integration_id`, `conditions`, `enforcement`, `bypass_actors`), e os oito campos de leitura da reversão são exatamente os que o GET traz além do corpo. Nada foi aplicado pelo time: o `updated_at` do 26701749 segue em 24/11. Se o passo voltar algum dia, vale a recomendação A3 do review (dizer na tela e na linha de comando que o 26701749 alcança também a `main`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, GET dos rulesets pela API do GitHub (só leitura: o 26701749, o 25432260, a lista de todos e `rules/branches/develop`) e comparação local do corpo do PUT com o estado lido. Sem segredo no diff.
