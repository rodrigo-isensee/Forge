---
tipo: qa
contrato: 1
pedido: v049
branch: dependabot/github_actions/develop/actions/setup-node-7.2.0
commit: a4e6735c7e506bd5ca8ce2a529a8e655967cd742
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: PR 1286, actions/setup-node 4.4.0 para 7.2.0 (E1.813)

O código do commit `a4e6735c` (3 linhas em `ci.yml` e `diario.yml`, pin do SHA `8fccf151`, v7.2.0) passa no CI. O PR como um todo está reprovado pelo head `51f08b8b`, por um defeito nos docs de parecer de outro papel (A1), fora do código testado.

## Achados
- A1 (bloqueante) docs/devops/v049-dependabot-setup-node-7.md:24 · o doc cita a stack no núcleo (npm, Node, linhas 24 a 26); NeutralidadeDoNucleo cai no CI do head 51f08b8b (job teto de pulados); o autor do parecer devops deve reescrever sem esses termos (R-NEUTRO)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Jobs que usam a action (instalação, bateria) rodam com a v7.2.0 | check-runs do CI em `a4e6735c` | versão nova da action no ambiente do CI (Node 24) | passou: instalação (python 3.14), bateria (python 3.14), bateria (passos), bateria (pareceres), bateria (verificações longas) e suíte partes 1 a 10 em success |
| Sem cache novo ativo | diff `0577bd10..a4e6735c` em `.github/` | cache automático depende de `package.json` versionado; não há | passou: só a linha `uses:` mudou (3 ocorrências), sem `cache:` |
| Escopo do diff | `git diff` | arquivo protegido da catraca | catraca falha no head, esperado: falta o rótulo do dono (afrouxa-regra), que não se pede nem se aplica aqui |

## Cenários e resultado real
- Evidência só do CI (sem teste local pesado, como o brief pede): todas as verificações da bateria em success em `a4e6735c`; catraca em failure (falta rótulo, esperado).
- No head atual `51f08b8b` (dois commits de parecer sobre o código): bateria e teto de pulados (python 3.12) falham em `NeutralidadeDoNucleo.test_nucleo_sem_termos_de_stack` (termos Node e npm em `docs/devops/v049-dependabot-setup-node-7.md`). Os demais jobs seguem em success. A falha vem do doc, não da action.
- Vermelho antes do verde e mutação: não se aplicam, não há teste novo nem regra de código no diff.
- ci: a4e6735c7e506bd5ca8ce2a529a8e655967cd742 verde (fora catraca, esperada).
