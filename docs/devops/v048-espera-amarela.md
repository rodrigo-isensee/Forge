---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-11-29
---
# Review de devops: v048 (PR 1041, espera amarela pela B2, E14.667, delta a8f90cb3..c1d83214)

- ci: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c verde

## Achados
- A1 (bloqueante) .github/workflows/espera.yml:15 · gatilho sem labeled, unlabeled e edited: com o rótulo do dono o catraca.yml roda de novo no mesmo head, mas o espera.yml não; o pending de catraca (espera rótulo) fica para sempre e o success documentado nunca é gravado. Incluir os três tipos.
- A2 (recomendado) .github/workflows/espera.yml:1 · actionlint e zizmor ausentes na estação; o workflow novo não passou pelos dois. Instalar por scripts/preparar-estacao.sh.

## Detalhes
Delta lido: espera.yml inteiro, remoção da escrita em ci.yml e catraca.yml, tests/test_espera_amarela.py (15 testes, rodei: OK) e docs/protecao-de-branch.md. Não existia parecer de devops anterior deste id (o docs/devops/v048-espera-amarela.md não existia na branch); os achados A1 a A3 que valem aqui são os do parecer de desenho de segurança (docs/security/v048-espera-amarela.md) e estão resolvidos: ci.yml e catraca.yml sem escrita, workflow próprio com guarda de fork e Dependabot, nove itens fixados por teste.

Conferido sem achado:
- Permissões: contents: read no workflow; actions: read e statuses: write só no job. Sem uses:, sem checkout, sem expressão dentro do run: (entrada só por env), sem continue-on-error, timeout-minutes 45 acima do teto de 2400 s.
- concurrency por número do PR com cancelamento; matriz CI e Catraca com fail-fast desligado.
- Só pending ou success, só os dois contextos com sufixo, nunca bateria nem catraca exatos; o sha alvo é o head do evento.
- R-CUSTO: o repositório é público (gh api do repositório, private=false), minutos sem custo; o polling do CI levou 17 min 15 s neste head. R-MAIN: nada escreve na main.
- Falha fechada: API que não lê é vermelho; teto estourado não grava e sai verde sem sinal.
- Limite documentado: o check run catraca (espera rótulo) segue verde ao lado do status amarelo; aceito, esconder pede checks: write.

Por que A1 bloqueia: o gatilho é opened, synchronize, reopened. O catraca.yml dispara também em labeled, unlabeled e edited. Quando o dono põe o rótulo, o run da Catraca refaz o agregador no mesmo sha (agora catraca exato), mas nenhuma perna do espera.yml acorda: o ramo success (sobre o pending antigo) só roda se o job começar com o run já terminado, e nada o dispara. O ícone do PR fica amarelo com o merge liberado, contra a ordem do dono e contra o texto de docs/protecao-de-branch.md ("quando a espera acaba no mesmo head, grava success"). Correção mínima: types com opened, synchronize, reopened, labeled, unlabeled, edited; a concurrency já cancela a perna anterior. O teste 9 compara nomes com o gatilho do catraca.yml: estendê-lo para exigir que o espera.yml cubra os mesmos tipos.

CI (G3), gh pr checks 1041 no head: todos verdes (suíte 1..5/5, instalação, passos, pareceres, verificações, teto de pulados, árvore, espera em andamento (CI) e (Catraca), catraca (conferência)); pendentes só bateria (espera parecer) e catraca (espera rótulo), que esperam o parecer e o rótulo.

## Custo e rollback
Sem custo de dinheiro. Rollback: reverter o commit; o workflow não guarda estado, e o status pending fica no head velho sem efeito no portão.
