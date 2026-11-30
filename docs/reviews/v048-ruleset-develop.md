---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: 8b25e2598df682aee5e5438625fe2c22ac826e2f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.795, passos do dono para proteger a develop)

Escopo: diff `f5c014d9..8b25e259` (`docs/protecao-de-branch.md` +59, `changelog.d/v048-ruleset-develop.md` +2). Só documento, nada aplicado no GitHub pelo time (confere: o diff não traz script nem chamada de escrita).

## Achados
- A1 (bloqueante) docs/protecao-de-branch.md:83 · Premissa falsa: o GET de rules/branches/develop em 30/11 traz non_fast_forward e deletion do ruleset 28232670 (ativo desde 27/11, bypass vazio); a develop já está protegida, e o E14.756 mandava conferir isso antes. Registrar o estado lido e retirar o passo.
- A2 (bloqueante) docs/protecao-de-branch.md:130 · A conferência por leitura não prova o passo: rules/branches/develop já lista deletion e non_fast_forward (ruleset 28232670), e a reversão (linha 139) diz desfazer a proteção, mas a 28232670 segue valendo. Cai junto com o A1.
- A3 (recomendado) docs/protecao-de-branch.md:86 · O PUT no 26701749 também alcança a main (alvo duplo); se um passo assim voltar, dizer na tela e na linha de comando que a mudança vale para as duas branches, não só pela nota da conferência.

## Parecer
Reprovado. Conferi por leitura (GET, sem escrita) os rulesets do repositório em 30/11:

- `26701749` `checks-obrigatorios-develop-main`: só `required_status_checks` com `bateria`, `bateria (python 3.14)` e `catraca`, `integration_id` 15368, `bypass_actors: []`. O documento acerta neste ponto, e o corpo do PUT repete a lista inteira de checks sem perder nenhum.
- `25432260` `merge-commit-homolog-main`: `pull_request`, `required_status_checks`, `non_fast_forward`, `deletion`. Bate com o texto.
- `28232670` `develop-sem-envio-forcado-nem-apagar` (criado em 2026-11-27, `enforcement: active`, alvo `refs/heads/develop`, `bypass_actors: []`): `non_fast_forward` e `deletion`. O documento não cita este ruleset.
- `gh api repos/<dono>/<repo>/rules/branches/develop` devolve `required_status_checks` (26701749), `non_fast_forward` (28232670) e `deletion` (28232670).

Por isso a frase central da seção (linha 83, "nada no servidor impede apagar a `develop` nem reescrever o histórico") é falsa, e o passo do dono que vem dela é redundante. Aplicar o passo não faz mal (as regras ficariam duplicadas), mas o documento ensina um estado errado, e a conferência e a reversão descritas não distinguem o efeito do passo do que já existe. O pedido já apontava o 28232670 na etapa E14.756 ("conferir primeiro, só lendo o GitHub").

Sugestão ao autor (devops-engineer): trocar a seção por um registro curto do estado lido, citando o ruleset 28232670 como a proteção da `develop` contra apagar e reescrever, com a leitura de conferência (`rules/branches/develop` com os dois tipos vindos do 28232670), e retirar o PUT e a reversão. O fragmento do changelog acompanha a nova descrição.

CI: sem PR aberto para a branch; a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde. Diff só de documentação; nenhum mutante cabe (sem guarda mudada).
