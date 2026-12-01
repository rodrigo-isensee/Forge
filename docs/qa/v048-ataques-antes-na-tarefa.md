---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 7aae99b6330a6815b0aea873f793908f5ff9e078
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 ataques antes na tarefa protegida (PR 1089, E14.966)

Escopo: só o diff contra a develop (`skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/mutantes/checagem-do-brief.json`, fragmento de changelog). Sem especificação de UX: as obrigações são as três do brief (invariante, M5, nenhuma regra some).

- ci: 7aae99b6330a6815b0aea873f793908f5ff9e078 verde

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

## Volta 1 (delta 79b9616..7aae99b: frase da skill, invariante, duas fixtures de conformidade)
| Ponto | Resultado |
|---|---|
| O invariante prende a frase nova | `tests.test_forge.RegrasInviolaveis`: 3 testes, OK. O padrão novo ("a `security-engineer` entrega os ataques que vai testar, até 3 linhas, e você os põe no brief antes do selo") casa 1 vez na SKILL; a redação velha ("escreve os ataques") tem 0 ocorrências. passou |
| As fixtures passam e cairiam se o hook aceitasse a escrita | `brief-contrib-security-engineer-write-bloqueia` e `-edit-bloqueia`: `executar_em_lote` verifica 2 de 2 (codigo 2, "é do jarvis"). Contra-teste: com `seguranca` (papel do hook) acrescentado ao `quem` das 3 entradas de docs/briefs em `hooks/conformidade.json`, as duas caem com `AssertionError: 0 != 2`; arquivo restaurado, cópia limpa. passou |
| M5 segue morto | `bin/forge-mutante tests/mutantes/checagem-do-brief.json`: M1 a M5 morreram, M5 em `skills/briefs-e-conferencia/SKILL.md:12` (rev=7aae99b6330a). passou |
