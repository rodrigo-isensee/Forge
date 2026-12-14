---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teste-maquina-privada
commit: 4931f06df2de3bb00e0819fcce9c69ed1074803a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (ambiente do forge-mutante por lista positiva, PR 1435)

Etapa E1.1867, head 4931f06d. Antes de começar, `gh pr view 1435 --json headRefOid` deu e0ab7d9d; o único commit depois de 4931f06d é o parecer de review (só `docs/reviews/`), sem código novo.

- ci: 4931f06df2de3bb00e0819fcce9c69ed1074803a verde

CI do head (check-runs de 4931f06d): as 10 partes da suíte, `teto de pulados`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, instalação, catraca e conferência verdes; `bateria (suíte verde, falta parecer)` verde. Pela decisão do dono de 13/12, a prova completa é o CI, sem linha de suíte local.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos, 0 bloqueantes.

## Achados

## Critério → teste → resultado
O pedido não tem CA-n de UX; a obrigação é a E1.1792 (S7, S8, X12): o filho do forge-mutante nos testes não herda `FORGE_*`, `PYTHON*` nem `CLAUDE_*` de quem roda a suíte.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S7/S8/X12: ambiente por lista positiva | `Execucao.test_ambiente_do_filho_nao_herda_o_de_quem_roda_o_teste` | variável herdada de fora (FORGE_ENTRADA, FORGE_NPROC, FORGE_PROC, PYTHONPATH, CLAUDE_PROJECT_DIR); máquina privada criada | passou no head, falha sem o isolamento |
| Os 4 pontos que rodam o script usam o ambiente isolado | suíte `test_forge_mutante` (Execucao, Cobertura) | n/a | verde no CI do head |

## Vermelho antes do verde
O diff é só teste (nenhuma linha de produção), então `forge-testes --vermelho` não tem o que voltar à base:

```
$ bin/forge-testes --vermelho 4c23d94 --modulos test_forge_mutante
... contagem: não prova (passa na base)=229
nenhum teste prova a mudança.
```
Esperado, porque a base tem o mesmo `bin/forge-mutante`. A prova do vermelho é a sonda no próprio teste (cópia descartável, árvore restaurada depois): com `rodar` voltado ao `{**AMBIENTE, "TMPDIR": ...}` antigo e `FORGE_ENTRADA=push FORGE_NPROC=1` no ambiente de quem roda:

```
FAILED (failures=1)
AssertionError: False is not true : a vez não passou pela máquina privada
```
No head, o mesmo teste: `Ran 1 test in 0.974s / OK`.

## Mutação
O diff não tem guarda nova nem mudada (só teste): não há spec de mutante a declarar.

## Segurança e acessibilidade
Sem gatilho de segurança (só teste); sem interface.

## Pendência
Os recomendados A1 (`-I` nos 3 pontos) e A2 (constante GIT_* comum) do review seguem como cartão depois do merge; QA não os promove.
