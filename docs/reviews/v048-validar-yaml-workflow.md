---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: db1a7af9ad14f3ef1690a09a31cdefb21668c8c7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · validador de YAML dos workflows (E13.6, PR #967)

4ª rodada (E14.30), só o delta 8bf54d37..db1a7af9 da volta 4, base a1971853. A 3ª rodada (E13.59, head 8bf54d37) reprovou pelos A1 e A2 (bloqueantes) e trouxe o A3 (recomendado).

## Delta lido
`forge-check parecer delta docs/reviews/v048-validar-yaml-workflow.md`: intervalo 8bf54d37..db1a7af9, no domínio só `tests/mutantes/v048-validar-yaml-workflow-b.json` e `tests/test_validar_yaml_workflow.py`; o script não muda. Nada mais foi relido.

## O que o delta resolve
- A1: M5 (`in " \t"` para `in " "`) e M6 (`while False and ...`) na guarda da linha 41, na spec `-b` (a principal está no teto de 16). Teste novo `test_tab_depois_do_traco_conta_na_coluna_do_item` com `-  \ta: 1` e `    a: 2`: o tab depois de `- ` põe o item na coluna 4 e a chave repetida aparece (o `-\t` do brief anterior não passa do `startswith("- ")` e não chegava à guarda). S1 agora morre.
- A2: M7 (`if not par:` para `if not par or resto:`) muda a condição da linha 49, e não o corpo; morre pela asserção do teste da linha sem par (o achado "valor simples" some), não por erro.
- A3: no alvo `.github`, a pasta de fora ganha `workflows/x.yml`. Sem a guarda do `.github` (S3), a saída passa a ser 1 e o teste falha; antes seria 2 de qualquer jeito.
- Tamanho (H1): 0 linhas de código no delta (só testes e spec).

## Verificação local (só o diff)
- `python3 -m unittest tests.test_validar_yaml_workflow`: 22 testes, OK.
- `bin/forge-mutante --processos 1`, uma chamada por spec: 16 de 16 e 7 de 7 morreram (M5 e M6 em :41, M7 em :49).
- `bin/forge-mutante --cobertura --base a1971853`: nenhuma linha `sem mutante`; :41 coberta por M5 e M6, :49 por M7. `--conferir --base a1971853`: trechos no lugar.
- `catraca (conferência)` do head passou (run 46175938460), sem a reclamação de :41 e :49.
- CI do head: run 46175938472, 13 pass e 5 pulados, fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer.
- ci: db1a7af9ad14f3ef1690a09a31cdefb21668c8c7 verde

## Sondas
- S1 · `scripts/validar-yaml-workflow.py:41` com `in " \t"` trocado por `in " "`, `python3 -m unittest tests.test_validar_yaml_workflow` · espera: FAILED · obtido: FAILED (failures=2)
- S2 · `scripts/validar-yaml-workflow.py:41` com `while False:` · espera: FAILED · obtido: FAILED (failures=5)
- S3 · `scripts/validar-yaml-workflow.py:68` só com `os.path.islink(pasta)`, `test_pasta_de_workflows_ou_github_como_link_sai_2` · espera: FAILED · obtido: FAILED (1 != 2 : .github)

## Parecer
Aprovado: o delta da volta 4 fecha o A1 e o A2 com mutantes e teste que morrem pela asserção e fecha o A3 com uma pasta de fora que dá teste ao `.github`; não mexe no script e não traz achado novo.
