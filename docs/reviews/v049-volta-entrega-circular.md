---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-volta-entrega-circular
commit: 48c5f6e3d493aba1b5692185df0519dc56fcd00a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 · PR 1164, a volta nasce do parecer reprovado conferido sem entrega conferida (E1.43)

Sou uma instância diferente da autora (E1.34). Esta é a 1.ª rodada, no head 48c5f6e3, com Base-sha 7d375a54. O QA e a segurança revisam o mesmo head em paralelo.

## Escopo lido
- Diff `7d375a54..48c5f6e3`, 4 commits: `bin/forge-check` (+28/-4: `reprovado_conferido_no_head`, `fora_do_brief`, a guarda do `gerar_volta` e o Entregar da volta sem entrega conferida), `tests/test_forge_check_volta.py` (6 testes), as specs `tests/mutantes/v049-volta-entrega-circular.json` (VEC-M1 a M8) e `-2.json` (VEC-M9), o fragmento `changelog.d/`.
- Fora da lista do brief de código, os dois cabem:
  - `bin/forge-testes:166`: uma linha, `test_forge_check_volta` no mapa `FORGE_CHECK`. O módulo novo executa o `bin/forge-check`, e o `test_testes_tocados` exige que ele esteja no mapa. Sem a linha, a suíte fica vermelha.
  - `tests/mutantes/v048-entrega-ignora-espera-rotulo.json`: o M2 mantém o id, a guarda e o teste, e só o `de`/`para` mudam para a linha nova. `if False and not reprovado_conferido_no_head(` desliga a guarda inteira, como o `if False:` de antes. Sem o realinhamento, o `ConferirTodas` acusa o trecho ausente. O M2 morreu no head (abaixo).
- Tamanho (H1): cerca de 30 linhas de código mais 1 do mapa, com um comportamento só.

## Checklist
1. **Faz o pedido.** Quebra o círculo do E14.875: o `gerar --volta` aceita, no lugar da entrega conferida, um parecer `reprovado` da própria branch que é o do último `parecer conferido` do `## Histórico`. Com entrega conferida, o caminho de antes fica intacto (ramo `elif cobertos`).
2. **Regras e ataques.** A1 a A4: a âncora é a mesma do `pr` e da VOLTAS-REVISOR-WT. Vale o P fora da ref (`ultimos.get(rel) == p["commit"]`, com o commit vindo de `conferidos_fora_da_ref`) ou o blob do P na ref, sendo P ancestral (`parecer_trazido`). O P ilegível já falha fechado antes, em `conferidos_fora_da_ref`. A5: o fora do brief sai como linha `PREENCHER`, e o brief com `PREENCHER` não sela. A6: o Entregar não diz "já conferido". O `--desde` sai de `desde_da_branch`: sem base da própria branch, é o Base-sha. Isso está provado em `test_sem_conferida_a_prova_da_entrega_parte_do_base_sha`, com a entrega conferida de outra branch ignorada. O `forge-check pr` não foi tocado, e o merge segue exigindo a entrega conferida do head. Nenhum trecho de `invariantes` foi tocado. A `catraca (conferência)` passou.
3. **Legibilidade.** São duas funções pequenas, com docstring que cita o ID. A mensagem de recusa nomeia as duas saídas.
4. **Erros.** `fora_do_brief` usa o `nomes_do_intervalo` não estrito: se o git falhar, a lista volta vazia e a linha `PREENCHER` some (A1). Não bloqueia, porque a conferência da entrega da volta lê o diff inteiro desde o Base-sha e recusa o arquivo fora do escopo.
5. **Segurança.** O parecer é do `security-engineer`, no mesmo head.
7. **Testes.** São 6 testes de comportamento em subprocesso, sobre a base do `BriefDeVolta`, sem herdar os testes dele. Cobrem o ramo que passa, a prova pelo Base-sha e as 3 recusas dos ataques A2 a A4, além da recusa sem conferência. Há um mutante por guarda, 9 no total, e todos morreram.
9. **Commits.** São 4 commits coerentes, em Conventional Commits em português.
10–13. Não há ADR, mecanismo novo nem flag. A mensagem de recusa mudou, e o teste antigo que a lê (`test_brief_volta_selada.VoltaSemEntregaConferida`) segue verde.

## Verificação
- ci: 48c5f6e3d493aba1b5692185df0519dc56fcd00a verde
- Pelo `gh pr checks 1164` no head 48c5f6e3, passaram: suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, catraca (conferência) e árvore já provada. Os jobs "push na develop" ficaram em skipped, como devem no PR. Ficam de fora, como manda o G3: `catraca` (falha só pela espera do rótulo), `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes.
- `python3 -m unittest tests.test_forge_check_volta tests.test_brief_volta_selada.VoltaSemEntregaConferida`: 8 testes, OK (ambiente limpo, `env -i`).
- Mutação, com 1 processo e carga abaixo de 8, no rev 48c5f6e3d493:
  - `bin/forge-mutante --processos 1 tests/mutantes/v049-volta-entrega-circular.json tests/mutantes/v049-volta-entrega-circular-2.json`: VEC-M1 a M9 morreram. O VEC-M7 morreu por erro do teste, não por falha de asserção (A2).
  - `bin/forge-mutante --processos 1 --ids M2 tests/mutantes/v048-entrega-ignora-espera-rotulo.json`: o M2 morreu.

## Achados
- A1 (recomendado) bin/forge-check:5208 · fora_do_brief usa nomes_do_intervalo sem estrito: falha do git devolve lista vazia e a linha PREENCHER some (falha aberta); usar estrito=True e recusar o gerar com None, como o C-12 pede
- A2 (recomendado) tests/test_forge_check_volta.py:49 · o next() sem padrão faz o VEC-M7 morrer por StopIteration (erro), não por asserção; usar next(..., "") e afirmar a linha, para o mutante morrer pelo comportamento

## Parecer
Aprovado. O diff tira a volta do círculo do E14.875 com uma segunda âncora do Jarvis, o `parecer conferido` do parecer reprovado da branch, lido pelas mesmas funções do `pr` e da VOLTAS-REVISOR-WT. Os ataques A1 a A6 têm guarda, e os A2 a A4 têm teste e mutante. Os dois arquivos fora da lista cabem: são exigidos pela suíte e pelo `ConferirTodas` e não mudam comportamento. O CI do head está verde, e os 10 mutantes morreram. A1 e A2 são recomendações e viram cartão depois do merge (`R-REVIEW`).
