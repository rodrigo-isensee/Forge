---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp12-dado-real-cedo
commit: db66fffe0a4eb37c7a4c562efab60893e30ff19f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 BP12 dado real cedo (E14.755, PR 1058)

Mudança só de texto: uma linha em `skills/qa-testing/SKILL.md` (seção E2E) e o fragmento `changelog.d/v048-bp12-dado-real-cedo.md`. Sem código, sem teste novo nem regra de código: vermelho antes do verde e mutantes não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha neutra (`R-NEUTRO`): sem nome de projeto, stack ou regra de negócio | leitura do diff `c7616aea..db66fffe` | n/a | passou: só "banco", "navegador", "serviço", "parecer" |
| Não contradiz o resto da skill | leitura da skill inteira | n/a | passou: reforça "Zero violações" e o critério de pronto; nenhum trecho aceita teste pulado como verde |
| Fragmento de changelog presente | `git diff --stat` | n/a | passou: 1 fragmento, 2 linhas |

## Cenários e resultado real
- A linha manda citar comando e saída ou devolver como pendente, coerente com "O parecer de QA registra o comando e a falha observada".
- Escopo do diff: 2 arquivos, 3 linhas inseridas, nenhuma removida; nenhuma regra afrouxada.
- O CI do head estava com 3 checks pendentes (suíte partes 1/5 e 4/5, espera em andamento) quando o parecer foi escrito; a aprovação vale com o CI do head todo verde (PQ-2).
