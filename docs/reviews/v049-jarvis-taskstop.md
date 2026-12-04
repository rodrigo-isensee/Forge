---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-taskstop
commit: 5c6180eff9ee35422f91b965733dde361203304c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.273, PR 1193, TaskStop do Jarvis)

Revisada a branch inteira em `5c6180ef` (base `cc4aec78`): a entrega E1.249 (`a67849be`) e a volta E1.276 (`5c6180ef`). O `13b53d7f` é o parecer de QA, fora deste review.

- ci: 5c6180eff9ee35422f91b965733dde361203304c verde

## Parecer
Aprovado. Diff só de texto e configuração, 4 arquivos fora o parecer de QA:
- `agents/jarvis.md:4`: `TaskStop` na linha `tools:`.
- `skills/trabalho-em-paralelo/ritmo-e-corte.md:45`: quando usar (parado, duplicado, sem uso, para liberar a vaga) e nunca no meio de commit, envio ou junção, conferido pelo estado (relatório, log, `git log` da cópia). Fica na skill, não no núcleo, por orçamento; `jarvis.md:38` manda ler a skill antes de encerrar tarefa.
- Corte do passo 4 (`jarvis.md:29`): sai só "detalhe em `fluxo-do-pedido`", que o passo 1 já aponta; nenhum invariante cita o trecho, nenhuma regra se perde. O orçamento de caracteres fica com o CI verde (parte da suíte do PR).
- `tests/config.json`: quatro invariantes novos, cada um com motivo. No `jarvis.md`, `\ntools: [^\n]*\bTaskStop\b` e a leitura do `ritmo-e-corte` antes de encerrar tarefa (motivo por trecho, `R-TETO`); no `ritmo-e-corte.md`, `nunca o encerre nesse caso` e `não está no meio de commit, envio ou junção` (motivo do arquivo, ampliado para a guarda). Fecham os recomendados A1 e A2 da segurança.
- Fragmento `changelog.d/v049-jarvis-taskstop.md` presente, cobrindo E1.249 e E1.276.

Sem código executável no diff: sem guarda de `if`/`exit` a declarar em `tests/mutantes/`. Mutação à mão dos quatro invariantes (regex do `config.json` sobre o arquivo original e o mutado, sem rodar suíte, pela ordem do dono de hoje): tirar `TaskStop, ` do `tools:`, tirar `encerrar tarefa` da frase do `jarvis.md:38`, trocar `nunca o encerre` e cortar `envio ou junção` no `ritmo-e-corte.md:45`. Cada invariante casa no original e deixa de casar no seu mutante: os quatro mortos. Na 1.ª instância, em `a67849be`, `tests.test_jarvis_nucleo tests.test_orcamento_instrucao tests.test_forge.RegrasInviolaveis` deram `Ran 61 tests ... OK`; no head, vale o CI verde.

Commits em Conventional Commits, em português, um por mudança coerente.
