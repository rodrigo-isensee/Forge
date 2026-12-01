---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 79b9616ec1a0f11955fa301d5221b865c0b4d151
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 ataques antes na tarefa protegida (PR 1089, E14.966)

Escopo: só o diff contra a develop (`skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/mutantes/checagem-do-brief.json`, fragmento de changelog). Sem especificação de UX: as obrigações são as três do brief (invariante, M5, nenhuma regra some).

- ci: 79b9616ec1a0f11955fa301d5221b865c0b4d151 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O invariante prende a frase nova | `tests.test_forge.RegrasInviolaveis` (3 testes, OK); o padrão novo casa no arquivo e, com a frase removida, deixa de casar (verificação à mão: `False`); a base não tinha a frase (0 ocorrências) | frase removida ou alterada | passou |
| O M5 morre | `bin/forge-mutante tests/mutantes/checagem-do-brief.json` | trecho `de` do M5 igual ao texto novo da skill | passou |
| Nenhuma regra sumiu | leitura do diff linha a linha: R-BRIEF (gerar, selar, selo e hash, Z10), R-PROVA (`entrega conferida`, "Nunca escreva essa linha à mão"), R-REVIEW (paralelo, mesmo head), brief de volta (H2, `SendMessage`) e R-CUSTO intactos; só houve encurtamento de redação, mais a regra nova; os 5 invariantes do arquivo casam; `ChecagemDoBrief` OK (7 testes) | regra reescrita sem o termo protegido | passou |

## Provas
```
forge-mutante: pedido=checagem-do-brief rev=79b9616ec1a0 spec=ff44fccc...
M1 · morreu · skills/checagem-do-brief/SKILL.md:21
M2 · morreu · docs/engineering/brief-checklist.md:8
M3 · morreu · skills/checagem-do-brief/SKILL.md:20
M4 · morreu · skills/checagem-do-brief/SKILL.md:21
M5 · morreu · skills/briefs-e-conferencia/SKILL.md:12
```
Vermelho do invariante: o trecho novo não existe na SKILL da develop (0 ocorrências) e, retirado da SKILL atual, o padrão não casa; logo `RegrasInviolaveis` cairia sem a frase.
CI do head lido de `gh pr checks 1089`: tudo verde fora `bateria (espera parecer)`, que espera o parecer.
