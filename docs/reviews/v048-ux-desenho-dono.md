---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ux-desenho-dono
commit: 80365f2a0751653032b2d5ae8619934940151390
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (#1073, DESENHO-DO-DONO-FONTE-DA-TELA, E14.834, 1ª rodada, E14.859)

1ª rodada completa no head 80365f2a, diff `e83f6403..80365f2a`. É 1 commit com 4 arquivos: `skills/ux-design/desenho-do-dono.md` (novo, +8), `skills/ux-design/SKILL.md` (1 linha trocada), `tests/test_orcamento_instrucao.py` (+25) e o fragmento `changelog.d/v048-ux-desenho-dono.md` (+2). O diff só tem texto e teste, sem código de controle.

## Conferido
- Escopo (E14.834): o desenho do dono vira a fonte da verdade da tela, com casca primeiro e comparação lado a lado antes do merge da primeira parte de tela. O texto está num subarquivo da skill `ux-design`, com ponteiro, e o saldo no ux-designer é zero. As quatro regras estão no subarquivo, e a SKILL.md aponta para ele por `${CLAUDE_PLUGIN_ROOT}`. Nem mais, nem menos.
- A linha removida da SKILL.md (ponto de compromisso) repetia `agents/ux-designer.md:17`. O invariante de `tests/config.json` mora no agente, que o PR não toca, então nada protegido sai. A catraca do CI está verde.
- Divergência do desenho vira pergunta ao usuário (`R-DECISAO`) e, até a resposta, vale o desenho. A WCAG 2.2 AA fica como motivo de divergência e não é dispensada.
- Neutralidade (`R-NEUTRO`): o texto não cita ferramenta, framework nem projeto. Os caminhos `docs/ux/<demanda>/...` seguem a estrutura que a skill já usa.
- Testes afetados, rodados na raiz da cópia: `python3 -I -m unittest discover -s tests -p test_orcamento_instrucao.py`, Ran 11 tests, OK. A classe `DesenhoDoDono` confere o ponteiro, os trechos das quatro regras e que o subarquivo fica fora do que o agente carrega (`medir`). Como o diff não muda nenhuma guarda, não há mutante a declarar.
- Tamanho (H1): 0 linhas de código e um comportamento só. O commit segue Conventional Commits em português e cita a etapa. O nome do fragmento bate com a branch.
- ci: 80365f2a0751653032b2d5ae8619934940151390 verde

## Achados
- A1 (recomendado) skills/ux-design/desenho-do-dono.md:3 · Os aplicadores nomeados (quem implementa a tela e o tech-lead) não carregam a skill ux-design nem têm ponteiro para o subarquivo. A casca e a conferência dependem de alguém repassar. Cartão: ponteiro no checklist de review e no brief de tela.
- A2 (recomendado) skills/ux-design/desenho-do-dono.md:8 · "Parecer de interface" não é um tipo do ADR 0004, e a revisão do ux-designer gradua por severidade, sem bloqueante. A linha 3 diz que quem confere é o tech-lead. Nomeie um só portão, o review do tech-lead.

## Parecer
Aprovado. A regra é neutra, mantém o saldo zero no agente e não toca invariante. Os dois achados são sobre o alcance da regra (quem lê e qual parecer bloqueia), não defeito provado, e viram cartão depois do merge (`R-REVIEW`).
