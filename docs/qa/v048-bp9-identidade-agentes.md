---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp9-identidade-agentes
commit: 0d935a5bbe4c3711048511c2b8628d94fefb8297
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 BP9 guia de identidade dos agentes (E14.760, PR 1059)

Só texto: 3 arquivos (guia, nota do template, fragmento de changelog). Sem código, sem teste novo, sem mutante.
- ci: 0d935a5bbe4c3711048511c2b8628d94fefb8297 verde via 7db465e6edde6c4bc496d98b809bed1616de51cf (descendente só em docs/qa, docs/reviews e docs/security, gh pr checks 1059 todo verde; o run próprio do commit também: run CI 46468274826, Catraca, Espera e Obsoletas concluídos com sucesso; bateria e suíte partes 1 a 5 inclusas).

## Revalidação (volta 1, d673dd8a..0d935a5b, só docs/identidade-agentes.md)
- Delta lido por forge-check parecer delta: remete a docs/token-dos-agentes.md (existe), marca a opção C como dependente de gerador inexistente (até lá, A ou B), diz que o token fica no ambiente do agente e a contenção é escopo mínimo, validade curta e leitura negada, e que GIT_AUTHOR_* não prova autoria (D4 pendente com o dono, existe no desenho).
- R-NEUTRO: sem termo de projeto. Não pede credencial nem afrouxa proteção: reforça o Bypass (App incluso), valor antigo no gerenciador de senhas, workflow só sob pedido. Fato da C: gh api installation/repositories é o endpoint do token de instalação; gh api user dá 403. Correto.
- Sem achado novo. Parecer mantido: aprovado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R-NEUTRO: guia sem termo de projeto | leitura dos 3 arquivos | n/a | passou: só GitHub e conceitos genéricos |
| Não pede credencial nem afrouxa proteção | leitura | admin, `workflow`, bypass | passou: papel mínimo, nunca administrador, `workflow` só sob pedido, ruleset segue do dono |
| Fatos de token e proteção | conferência contra o que o GitHub documenta | validade, escopo, plano gratuito | passou: classic até 90 dias, fine-grained até 1 ano, token de App 1 hora, privado em plano gratuito sem proteção de branch, `workflow` ausente barra push em `.github/workflows/` |
| Referências existem | `docs/propostas/bp9-identidade-agentes.md`, `R-CONFORMIDADE`, `R-CUSTO` | n/a | passou |
| Docs válidos | `forge-check docs --base develop` | n/a | rc=0, `docs: ok` |
