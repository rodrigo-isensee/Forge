---
tipo: qa
contrato: 1
pedido: v049
branch: dependabot/github_actions/develop/actions/setup-node-7.2.0
commit: eecfdf3deea2df5b4fc2894cddbd522066d0a02c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: PR 1286, actions/setup-node 4.4.0 para 7.2.0 (revalidação, E1.818)

Revalidação no delta `ab85dae7..eecfdf3d`: o parecer de devops foi reescrito sem termos de stack, e o A1 do parecer anterior (cbfad68f) está resolvido. O código testado (`a4e6735c`, 3 linhas de `uses:` em `ci.yml` e `diario.yml`) não mudou: `forge-check parecer delta` informa "nenhum arquivo do domínio mudou" em `a4e6735c..eecfdf3d`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Jobs que usam a action rodam com a v7.2.0 | check-runs do CI em `eecfdf3d` | versão nova da action (Node 24) | passou: instalação, bateria (python 3.14), bateria (passos), bateria (verificações longas) e suíte partes 1 a 10 em success |
| Docs do núcleo sem termo de stack (A1 anterior) | NeutralidadeDoNucleo (teto de pulados, python 3.12) | R-NEUTRO | passou: teto de pulados (python 3.12) em success no head |
| Escopo do diff | `git diff` | arquivo protegido da catraca | catraca espera o rótulo do dono (afrouxa-regra), não se aplica aqui |

## Cenários e resultado real
- Evidência só do CI, sem rerrodar a suíte. No head, bateria e bateria (pareceres) falham só porque este parecer (R-QA) ainda estava reprovado: o log mostra "pareceres: failure" e "o último parecer não é aprovado"; saem do vermelho com este parecer aprovado e os demais pareceres.
- Vermelho antes do verde e mutação: não se aplicam, sem teste novo nem regra de código no diff.
- ci: eecfdf3deea2df5b4fc2894cddbd522066d0a02c verde (fora bateria (pareceres), bateria e catraca, que esperam o parecer e o rótulo)
