---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 21121a6d1b181b54eee3792a05590f88c0e679db
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048-grupo-a-integra (PR 1135, E14.1357)

- ci: 21121a6d1b181b54eee3792a05590f88c0e679db verde

## Achados
- A1 (bloqueante) bin/forge-check:2860 · duas cláusulas da guarda GRUPO-JUNCAO-MERGES-NAO-CONFERIDOS sem teste: tirar `not startswith(PREFIXO_DE_PARECER)` ou `m.group(2) == branch != m.group(1)` sobrevive à classe inteira (Q1, Q2); falta teste e mutante de cada uma
- A2 (recomendado) tests/test_selo_e_entrega.py:2285 · `FORA_DO_878 ='escopo…` perdeu o espaço depois do `=` no diff, ruído sem relação com o item; restaurar
- A3 (recomendado) tests/mutantes/v048-grupo-a-integra.json:1 · Q4 (sem `caminho`), Q5 (`len(outros) >= 1`) e Q6 (sem `not in shas`) sobrevivem; parecem equivalentes (briefs_selados sem pedido, assunto de octopus, P conferido); declarar `equivalente` com justificativa

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.1357: merge de item com brief selado de codigo passa | JuncaoDeItemSelado.test_merge_de_item_selado_passa | item selado | passou |
| item sem brief selado reprova | test_item_sem_brief_selado_reprova | brief ausente | passou |
| brief de outra etapa reprova | test_brief_selado_de_outra_etapa_reprova | etapa diferente de codigo | passou |
| assunto editado reprova | test_assunto_editado_reprova | assunto do merge sem edição | passou |
| merge em outra branch reprova | test_merge_em_outra_branch_reprova | group(2) igual à branch | passou |
| item que traz parecer reprova | test_item_que_traz_parecer_reprova | pasta de parecer | passou |
| sem o pedido, como antes | test_sem_o_pedido_reprova_como_antes | caminho ausente | passou |
| filtro de `parecer/` e item igual à branch | nenhum | prefixo de parecer, auto-merge | sem teste (A1) |

## Cenários e resultado real
- Classe `JuncaoDeItemSelado` no head: `Ran 7 tests ... OK`.
- Vermelho (manual; `forge-testes --vermelho` não terminou no prazo do sandbox): base 74aa8118 com o teste novo, `Ran 7 tests`, `FAILED (errors=6)`; o sétimo já passa na base por recusar como antes. Os 6 erros são TypeError da assinatura nova (prova fraca do comportamento).
- Mutantes do autor (`bin/forge-mutante tests/mutantes/v048-grupo-a-integra.json`, `rev=21121a6d1b18`): GJ-M1 a GJ-M5 morreram.
- Spec `tests/mutantes/revisor-wt-e6a-3.json` com M12 realinhado: M1 a M16 listados, todos morreram, M12 incluso (`bin/forge-check:3892`).
- Mutantes meus (spec fora do repositório): Q1 e Q2 sobreviveram, Q3 (group(2) igual à branch) morreu, Q4, Q5 e Q6 sobreviveram.
- CI: `gh pr checks 1135` no head 21121a6d: bateria (pareceres, passos, python 3.14, verificações longas), suíte 1 a 10, instalação, teto de pulados e catraca (conferência) em pass.
