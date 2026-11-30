---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: d0db1568e1c1005457dfa4ff4b5d9846574fd56e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-30
---
# Review de devops: v048 (PR 1041, espera amarela, E14.678, delta 0567d10f..d0db1568)

- ci: d0db1568e1c1005457dfa4ff4b5d9846574fd56e verde via e41a394d328ee80456e96429ebf8ab84c021299d

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · actionlint e zizmor seguem ausentes da estação (quem instala é scripts/preparar-estacao.sh); sem a varredura estática do workflow. Vira cartão depois do merge.

## Detalhes
O delta de workflow é uma linha (espera.yml:23-25): o grupo de concorrência passa a `espera-<PR>-<classe>`, com classe `rotulo` para labeled, unlabeled e edited e `head` para opened, synchronize e reopened; `cancel-in-progress: true` mantido. Isso resolve o defeito provado em docs/qa/bugs/v048-espera-cancela-perna-ci.md: rótulo ou edição cancelava a perna CI que ainda esperava o run do head e o amarelo nunca era gravado nem encerrado. Conferido por leitura: a expressão `contains(fromJSON('[...]'), action) && 'rotulo' || 'head'` é válida (o valor truthy do `&&` evita a armadilha do `||`); a perna CI da classe rótulo sai com 0 sem gravar, então não há perda; um novo synchronize ainda cancela a espera obsoleta do head. Sem mudança em permissões (`contents: read`, `actions: read`, `statuses: write` só no job), guarda de fork e Dependabot, só pending ou success, contextos com sufixo, sem checkout, timeout 45 min; ci.yml e catraca.yml seguem sem escrita.

Teste novo `test_7b_o_grupo_de_concorrencia_separa_rotulo_e_edicao_do_head` fixa o grupo e a expressão; li o diff, não rodei a suíte (ordem do dono 29/11 20:51).

Achado A1 do parecer anterior (gatilho sem labeled, unlabeled, edited) segue resolvido; nenhum bloqueante aberto.

CI (G3): o run do Revisar-sha foi cancelado pelo envio dos pareceres de QA, segurança e review; o run do descendente e41a394d (diff só em docs/qa, docs/security, docs/reviews) está verde: suíte partes 1 a 5, instalação, bateria (passos, verificações longas, python 3.14, pareceres), árvore, cancela runs, catraca (conferência) e espera em andamento (Catraca). Pendentes só bateria (espera parecer), catraca (espera rótulo) e espera em andamento (CI), que esperam o parecer e o rótulo por desenho.

Limite aceito e documentado: o check run catraca (espera rótulo) segue verde ao lado do status amarelo.

## Custo e rollback
Sem custo de dinheiro (repositório público). Rollback: reverter o commit; o workflow não guarda estado.
