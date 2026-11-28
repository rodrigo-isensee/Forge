---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: 8bf54d3793253f733dcac2c1cfe236db9a95c01d
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · validador de YAML dos workflows (E13.6, PR #967)

3ª rodada (E13.59), só o delta 418faf58..8bf54d37 da volta 3, base a1971853. A 2ª rodada (E13.46, head 418faf58) aprovou no delta, com o A4 da segurança aberto.

## Delta lido
`forge-check parecer delta docs/reviews/v048-validar-yaml-workflow.md`: intervalo 418faf58..8bf54d37, no domínio `scripts/validar-yaml-workflow.py`, `tests/mutantes/v048-validar-yaml-workflow.json`, `tests/mutantes/v048-validar-yaml-workflow-b.json`, `tests/test_validar_yaml_workflow.py`. Nada mais foi relido.

## O que o delta resolve
- A4 da segurança (laço dos itens): `startswith("- ", i)` por índice e um só recorte depois do laço; mesma coluna do código antigo (1 + brancos depois do `-`). Medi: 256 mil `- ` em 0,048 s, folga de cerca de 10 vezes sobre o teto de 0,5 s do teste; o M4 da `-b` (recorte dentro do laço) morre.
- A5 da segurança: `.github` ou `.github/workflows` como link sai 2 antes do `glob`, mensagem só com o caminho; o teste cobre os dois alvos e afirma "é link" e a ausência do conteúdo de fora.
- A1 da 2ª rodada (e A3 da 1ª): `_rodar` único com `-I` e `env={"PATH": "/usr/bin:/bin"}`; carga do script em `setUpModule`.
- M2 e M10 da spec principal e M1 da `-b` agora morrem pela asserção (`and False`, `break`, `or "x:"`), não por erro.
- Tamanho (H1): 18 linhas de código no delta. Dentro do teto.

## Verificação local (só o diff)
- `python3 -m unittest tests.test_validar_yaml_workflow`: 21 testes, OK.
- `bin/forge-mutante --processos 1`, uma chamada por spec: 16 de 16 e 4 de 4 morreram; `--conferir --base a1971853`: trechos no lugar.
- `bin/forge-mutante --cobertura --base 418faf58`: `sem mutante · scripts/validar-yaml-workflow.py:41`.
- CI do head 8bf54d37 (run 46172813735) ainda pendente na suíte e nas baterias; `catraca (conferência)` (run 46172813742) falhou por R-QA, não por espera de parecer: "sem mutante · scripts/validar-yaml-workflow.py:41 · j < len(resto) and resto[j] in ' \t'; sem mutante · scripts/validar-yaml-workflow.py:49 · not par".

## Achados
- A1 (bloqueante) scripts/validar-yaml-workflow.py:41 · guarda nova `j < len(resto) and resto[j] in " \t"` sem mutante declarado (R-QA; a catraca falha no head), e o ramo do tab depois do `-` não tem teste: a troca para `in " "` sobrevive (S1). Declare o mutante e um teste com `-\t` que o mate
- A2 (bloqueante) tests/mutantes/v048-validar-yaml-workflow.json:101 · o M10 deixou de mudar a condição `not par` (:49) e passou a trocar o corpo, igual ao M15; a condição ficou sem mutante e a catraca acusa :49. Volte um mutante sobre a condição que morra pela asserção, ou isente com motivo
- A3 (recomendado) tests/test_validar_yaml_workflow.py:134 · no alvo `.github`, a pasta de fora não tem `workflows/`: sem a guarda a saída também seria 2 (nenhum workflow) e a ausência do conteúdo não prova nada; ponha `workflows/x.yml` em `fora` nesse caso

## Sondas
- S1 · `scripts/validar-yaml-workflow.py:41` com `in " \t"` trocado por `in " "`, `python3 -m unittest tests.test_validar_yaml_workflow` · espera: FAILED · obtido: OK (21 testes)
- S2 · `scripts/validar-yaml-workflow.py:41` com `while False:` · espera: FAILED · obtido: FAILED (failures=3)

## Parecer
Reprovado: a volta 3 resolve o A4 e o A5 da segurança e os recomendados do review e do QA, mas a guarda nova da linha 41 e a condição da linha 49 (que perdeu o M10 na reescrita) ficaram sem mutante, o que a `catraca (conferência)` do head já reprova (R-QA), e o ramo do tab depois do `-` não tem teste (S1). A correção é só de testes e spec, sem mexer no script.
