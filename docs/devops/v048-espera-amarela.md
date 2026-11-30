---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: 0567d10f30a5618e521bff5e313b927ad75f13b8
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-29
---
# Review de devops: v048 (PR 1041, espera amarela, E14.674, delta 3eba0ce4..0567d10f)

- ci: 0567d10f30a5618e521bff5e313b927ad75f13b8 verde

## Detalhes
A1 do parecer anterior (gatilho sem labeled, unlabeled e edited) resolvido: espera.yml:15 agora traz `types: [opened, synchronize, reopened, labeled, unlabeled, edited]`, os mesmos do catraca.yml:8.

Fluxo do rótulo conferido por leitura: nesses tipos a perna Catraca filtra o run com `created_at >= updated_at` do PR (o run nascido do evento); o agregador do run novo traz o job `catraca` exato, o run termina em success, o sinal antigo está pending e o ramo grava `success`. A perna CI sai com 0 sem gravar (rótulo não reroda o CI). Se o run ainda não nasceu ou não terminou, o laço espera até o teto de 2400 s e não grava nada. A concurrency por PR cancela a perna anterior. Permissões, guarda de fork e Dependabot, só pending ou success e contextos com sufixo: sem mudança.

Teste novo `test_rotulo_e_edicao_so_esperam_o_run_de_catraca_nascido_do_evento_e_o_ci_nao_espera` cobre os três tipos (CI não grava, Catraca grava success, filtro de data na consulta) e o controle com synchronize; o item 7 da fixação exige os seis tipos. Não rodei a suíte (ordem do dono 29/11 20:51): li o diff do teste e o CI do head.

CI (G3), `gh pr checks 1041` no head: suíte partes 1 a 5, instalação, bateria (passos, verificações longas, python 3.14, pareceres), teto de pulados, árvore, cancela runs, catraca (conferência) e espera em andamento (Catraca) verdes; pendentes só bateria (espera parecer), catraca (espera rótulo) e espera em andamento (CI), que esperam o parecer e o rótulo por desenho.

Limite aceito e já documentado: o check run catraca (espera rótulo) segue verde ao lado do status amarelo. actionlint e zizmor continuam ausentes da estação (recomendado A2 do parecer anterior, vira cartão depois do merge; instala `scripts/preparar-estacao.sh`).

## Custo e rollback
Sem custo de dinheiro (repositório público). Rollback: reverter o commit; o workflow não guarda estado.
