---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (melhoria/v048-volta-conta-pelo-historico, #1127, E14.1284)

Revalidação da volta 2 (H3). Li só o delta de `forge-check parecer delta docs/reviews/v048-volta-conta-pelo-historico.md`, intervalo `6d9ccfa9..5a77b7ad`, sem o que veio da develop. No domínio estão `bin/forge-check` (`voltas_da_branch` e `TETO_DO_BRIEF_SELADO`), `bin/forge-testes` (resolução do merge), o fragmento em `changelog.d/`, as specs `tests/mutantes/v048-volta-conta-pelo-historico{,-2}.json` e `v0480-g1-1-uma-volta-3.json`, e `tests/test_volta_conta_pelo_historico.py`. O parecer anterior (`6d9ccfa9`) aprovou com o A3 recomendado.

## Verificação
- ci: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1 verde
- `gh pr checks 1127`: o run 46824339940 tem `headSha` 5a77b7ad, está `completed` e `success`. Todos os checks deram `pass`: as 10 partes da suíte, a instalação, `bateria (passos)`, `bateria (espera parecer)`, `catraca (conferência)` e `teto de pulados`. Só os jobs de push na develop e a cobertura informativa ficaram `skipping`. Nenhum check está pendente.
- Mutantes rodados no `5a77b7ad` com 1 processo. Morreram M8 (`:5159`), M9 e M10 (`:5157`) de `v048-volta-conta-pelo-historico-2.json`, M1 (`:5155`) da spec 1 e M19 (`:5163`) de `v0480-g1-1-uma-volta-3.json`.
- `bin/forge-mutante --cobertura --base 6d9ccfa9`: em `bin/forge-check`, a única guarda nova é a 5157, coberta por M9 e M10. Nada ficou descoberto no arquivo.
- `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada`, com ambiente limpo: 27 testes, OK.
- Tamanho (H1): cerca de 10 linhas de código no delta de `bin/forge-check`. Com as rodadas anteriores, o item continua dentro do teto.

## Pontos conferidos
- **A4 da segurança (S6), resolvido.** A saída do próprio brief (`not arq.is_symlink() and arq.resolve() == proprio`) passou para depois da prova do sha256. Um brief à mão gravado com o nome de uma volta selada não tem o sha nos selos desse nome: conta como volta sem prova e não sai da contagem. `test_a_mao_no_nome_de_volta_selada_conta` exige "volta 3 do item" e mata o M8, que devolve a guarda para antes da prova. O link para o próprio segue sem sair da contagem (A1, S4), e o M19 realinhado continua morrendo.
- **Teto `TETO_DO_BRIEF_SELADO` (A3 anterior), resolvido.** O arquivo regular é aberto uma vez e o tamanho vem de `os.fstat` no descritor aberto, não de um `stat` no caminho. Acima de 1 MiB, nada é lido e o brief conta como sem prova. Abaixo do teto, a leitura é `f.read(TETO + 1)`, limitada mesmo que o arquivo cresça depois do `fstat`, e um conteúdo que cresceu não bate com o sha. A fila nomeada continua de fora pelo `is_file()` (M1).
- **Testes da borda.** `test_selado_acima_do_teto_conta_sem_ser_lido` (teto + 1 byte, "volta 2") mata o M9 (`if True`). `test_selado_no_teto_e_lido` (exatamente 1 MiB, lido e fora da contagem por ser de outro item, "volta 1") mata o M10 (`<` no lugar de `<=`). Os dois lados da borda ficam provados.
- **Merge com a develop em `bin/forge-testes`.** Os dois lados entraram no conflito. `FORGE_CHECK` tem `test_volta_conta_pelo_historico` (da branch) e `test_historico_sem_remover_selo` (do #1128), e `RODAM_OS_HOOKS` mantém o `test_historico_sem_remover_selo` da develop. Cada nome aparece no arquivo o mesmo número de vezes que na develop, mais o da branch. `bin/forge-testes --listar` com `bin/forge-check` lista os dois e, com `hooks/conformidade.py`, lista o `test_historico_sem_remover_selo`.
- **Fragmento do changelog.** Descreve as duas mudanças (próprio só com o sha e teto de 1 MiB) com a etapa E14.1278.

## Parecer
Aprovado. O A4 da segurança e o A3 do review estão resolvidos, com teste do ramo de falha, teste dos dois lados da borda e os mutantes M8 a M10 morrendo. O merge com a develop manteve as listas dos dois lados.
