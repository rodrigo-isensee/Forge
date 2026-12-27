---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 04c9b2531d8c46974f0981aec908be8860b4ff2a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v052, E900.515 (PR 1807, só o hook)

Aprovado, sem achado aberto. O hook é o já aprovado, sem alteração, e o script é o da develop.

Gatilhos: controles do Forge (`hooks/parecer.py`, `hooks/_comum.py`, `hooks/hooks.json`).

- ci: 04c9b2531d8c46974f0981aec908be8860b4ff2a verde

## O que mudou desde o aprovado
Comparação por blob com `0bafab7ab488` e `236018f77`, e `forge-check parecer delta`:

| Arquivo | Aprovado | Agora | Develop |
|---|---|---|---|
| `hooks/parecer.py` | `292d6e089` | `292d6e089` | muda neste PR |
| `hooks/_comum.py` | `96cf1b927` | `96cf1b927` | muda neste PR |
| `hooks/hooks.json` | `a4d0315ca` | `a4d0315ca` | muda neste PR |
| `tests/test_hook_promocao_sai_do_rascunho.py` | `937995bc1` | `937995bc1` | novo neste PR |
| `scripts/promover-homolog.py` | `87e0c263c` | `321925bea` | `321925bea` |

O script chegou pela develop e não está no diff do PR. A diferença dele para o aprovado é o texto da guarda e a leitura do caminho de repositório alternativo com caractere especial.

## Achados anteriores
| Achado de `236018f77` | Estado | Prova |
|---|---|---|
| A1 (recomendado), promessa maior que a guarda | fechado | `scripts/promover-homolog.py:28` e `:238` dizem quais formas a guarda cobre e o que ela não detecta; o fragmento de changelog deste PR não promete mais que isso. |

## O agente ganha algo além de tirar do rascunho a promoção aprovada?
**Não.** Comparei a decisão do hook da develop com a deste PR, comando a comando, sobre o mesmo repositório de brinquedo e com o script da develop:

| Grupo | Develop | Este PR |
|---|---|---|
| `gh pr ready promocao/<versão>`, conferência aprovada | recusa | passa |
| o mesmo, com parecer reprovado | recusa | recusa |
| o mesmo com outro repositório, atribuição, lançador ou outro comando na chamada | recusa | recusa |
| o mesmo com `--undo` (volta ao rascunho) | passa | passa |
| junção da promoção, em todas as formas testadas | recusa | recusa |
| junção da homolog na main | recusa (`R-MAIN`) | recusa (`R-MAIN`) |
| `ready` e junção das outras branches, e a API | igual | igual |
| num projeto | igual | igual |

A única mudança de recusa para aceite é a primeira linha. Parênteses, segundo plano ou comentário em volta do mesmo comando também passam, e a ação é a mesma.

**afrouxamento real: sim, só o mandado** (ordem do dono de 25/12/2026, 22:14), declarado no título do PR.

## Provas
- Ataques das rodadas anteriores, refeitos sobre o script da develop: os quatro estados locais do clone que escondiam o parecer desatualizado, e variáveis herdadas da sessão com parecer reprovado. Todos recusam.
- `tests.test_hook_promocao_sai_do_rascunho`: 31 testes, `OK`, na cópia de revisão.
- Suíte, instalação e mutação das quatro specs do diff: verdes no CI do commit revisado. `bateria (pareceres)` e `bateria` esperam os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas só em repositório de brinquedo, com remoto local e `gh` falso, e os testes do hook. O `gh` real não foi exercitado nesse comando.
