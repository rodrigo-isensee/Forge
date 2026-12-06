---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-log-por-branch
commit: 60d440c9c031cba3e71abc4c1f37d3fc7394f8c9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049, PR 1277 (MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES), volta 1

Etapa E1.723. Revalidação só no delta (H3, `R-REVIEW`): `forge-check parecer delta docs/reviews/v049-mutante-log-por-branch.md`, intervalo `b7627aab..fb4d97f6` (o head do PR soma só o parecer de segurança ao `60d440c9`).

- delta lido: `bin/forge-mutante` (+23 -11: uso `:42-46`, `com_log` `:1029-1049`, preâmbulo do `main` `:1495-1499`, `:1516-1517`, `:1529`), `tests/test_forge_mutante_log_branch.py` (+59 -10), `tests/mutantes/v049-mutante-log-por-branch-2.json` (novo, M9 a M11), `tests/mutantes/v049-mutante-log-por-branch.json` (M4), `changelog.d/v049-mutante-log-por-branch.md` (1 linha). Já lido na rodada anterior: o resto da branch, sem mudança.

## Achados
- A1 (recomendado) bin/forge-check:5691 · (da 1.ª rodada, sem mudança) o PQ do autor gerado pelo brief segue com o log comum `forge-mutantes.log`, e nenhuma skill manda usar `--log`; ligar o PQ ao log por branch e citar `--log` em skills/qa-testing/comandos.md vira cartão.
- A2 (recomendado) tests/test_forge_mutante_log_branch.py:73 · (da 1.ª rodada, sem mudança) o ataque do cartão (dois itens sobrescrevendo o mesmo log) não ficou reproduzido antes do conserto; o teste antigo cai só porque `--log` não existia.

## Sondas

## Parecer
**Aprovado.** O delta fecha os três achados da segurança (f0ce5636) sem sair do comportamento da E1.688.

- Desenho, preâmbulo: `escolher` e `dirigir` rodam sob `redirect_stdout` de um `Eco` para um `StringIO` só com `--log` (`:1495-1499`, `:1516-1517`); sem `--log`, `saida` é o próprio `sys.stdout` e nada muda. O preâmbulo entra no log logo depois de `head=` e `branch=` (`:1045`), então o `só os ids:` chega ao `motivo_da_prova` e a rodada parcial volta a ser recusada (o teste novo chama o leitor real do `bin/forge-check`).
- Desenho, ecoar em vez de recusar `--base` com `--log`: concordo. A V2 manda o autor rodar a mutação só no diff com `--base <Base-sha>`; recusar a combinação tiraria a prova justamente da rodada que a prática pede. Ecoar deixa `base= mb= rev=` e `fora do diff:` visíveis no log; conferir o `base=` contra o Base-sha (ou recusar `fora do diff:`) é do leitor em `bin/forge-check` (`motivo_da_mutacao`), fora do delta: o cartão já registrado no parecer de segurança (E1.722) basta, sem achado duplicado aqui.
- Desenho, `com_log` sem `O_TRUNC`: abre com `O_RDWR | O_CREAT | O_NOFOLLOW` e `0o600`, lê até 4096 bytes, recusa (rc 2, sem rodar nem escrever) se a 2.ª linha não é `branch=<a mesma>` e só então faz `seek(0)` e `truncate()` (`:1033-1044`). Arquivo vazio passa, e é o caso do log recém-criado; a janela residual de dois criadores simultâneos (segurança) não forja prova, porque `head=` e `rev=` amarram o log ao head. `errors="replace"` evita quebra com conteúdo alheio não UTF-8, que cai na recusa.
- Tamanho: o item soma 83+ e 3- no `bin/forge-mutante` (uso incluso) desde a base `6783ca1b`, um comportamento, dentro do H1; o delta é 23+ e 11-.
- Guardas do delta, um mutante por linha: `if texto and ... != [branch=]` (M9), o ternário `saida = Eco(...) if args.log` (M10), o preâmbulo passado a `com_log` (M11) e o `O_NOFOLLOW` da nova abertura (M4 reforçado: o alvo do link agora é vazio, para a reconferência da 2.ª linha não mascarar o mutante). Cada um com teste de comportamento do ramo; subprocesso com `-I` e ambiente limpo.
- Rodado aqui (cópia nova em fb4d97f6, código igual ao 60d440c9): `python3 -m unittest tests.test_forge_mutante_log_branch` OK; `bin/forge-mutante tests/mutantes/v049-mutante-log-por-branch.json tests/mutantes/v049-mutante-log-por-branch-2.json --ids M4,M9,M10,M11`: M4 `:1033`, M9 `:1040`, M10 `:1496`, M11 `:1529`, todos `morreu`, rc=0.
- Fragmento do changelog atualizado com o `só os ids:` e o `base=`; o uso do `--log` (`:42-46`) também.
- CI do head: run 47604195852 (headSha 60d440c9, success): suíte 10/10, instalação, bateria (python 3.14), verificações longas, passos, pareceres e teto de pulados verdes; catraca 47604238736 success.

- ci: 60d440c9c031cba3e71abc4c1f37d3fc7394f8c9 verde
