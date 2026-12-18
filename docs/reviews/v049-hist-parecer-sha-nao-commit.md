---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hist-parecer-sha-nao-commit
commit: b502e2d450ea95535629ba14ad50c912bf3cc2c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (PR 1589, HIST-PARECER-SHA-NAO-COMMIT PR-1, etapa E1.2821)

Primeira rodada do review de código no head `b502e2d4`, diff inteiro contra a `develop` (base `573b5309`), na cópia própria `~/.forge-contrib/wt/v049-hist-parecer-sha-nao-commit-tech-lead-2`, instância diferente da autora (E1.2808). Lido contra os 15 ataques de `docs/security/ameacas/v049-hist-parecer-sha-nao-commit.md` do quadro.

- ci: b502e2d450ea95535629ba14ad50c912bf3cc2c8 verde
Run 50355469982 no head: todos os checks concluídos e verdes (suíte 10/10, instalação, mutação das 6 specs do diff), fora `bateria (espera parecer)` e `catraca`, que esperam o parecer e o rótulo.

afrouxamento real: não. A falha fechada segue para todo sha ilegível sem correção vinculada; a linha só sai quando o blob dela é gravado pelo commit da correção, e esse commit passa pelas mesmas conferências de hoje (`e_ancestral`, `branch:` do frontmatter).

## Achados
- A1 (recomendado) bin/forge-check:3021 · com uma correção presente mas sem vínculo (blob de outro arquivo ou rodada), a mensagem segue mandando gravar a correção; o modelo de ameaças (A3) pede `correção <C7> sem efeito`. Fica para o PR-2 (cartão depois do merge).
- A2 (recomendado) tests/test_hist_parecer_sha_nao_commit.py:70 · o A1 do modelo pede o `pr` com rc diferente de 0 e a mensagem do ausente sob a correção forjada; o teste lê só o par de `ultimos_do_historico` e o `motivo_do_ilegivel` à parte. O código está certo; falta o caso ponta a ponta.

## Sondas

## O que foi conferido
- **Regra de leitura** (`bin/forge-check:2991-3013`, `conferidos_do_historico`): a linha X sai só por linha posterior (`linhas[:j]`, A6) do `## Histórico`, com uma só marca `no lugar do blob` e um só `parecer conferido <sha40>` (A8), `<h>` de 7 a 40 hexadecimais minúsculos comparado por `startswith` sem truncar (A5), X ilegível (`nomes[i] is None`, A2) e X entre os blobs que C grava no diff `C^1 C` (`blobs_gravados`, A1, A3); o texto do PR não entra (A4). C fica na posição de X e a linha da correção sai da conta (A7).
- **`blobs_gravados`** (`:2982-2988`): `diff --raw -z --no-abbrev`, modo novo 100644, 100755 ou 120000; gitlink e apagado fora (o sha deles não é blob); git que falha devolve conjunto vazio (falha fechada).
- **Leitor único** (A14): `ultimos_do_historico` e `merges_nao_conferidos` leem pela mesma função; `conferidos_fora_da_ref` e `pareceres_da_ref` passam por `ultimos_do_historico`. O teste estrutural fixa `PARECER_CONFERIDO` só na definição e na função.
- **Custo** (A13): um `diff` por sha lido, guardado em `NOMES_DO_CONFERIDO` (só o lido, o commit não muda), e um por linha de correção; o `entrega` reaproveita o cache entre `merges_nao_conferidos` e `pareceres_conferidos`. Cresce com as linhas, não com o produto.
- **Mensagem** (`:3016-3023`): `não é commit (<tipo>)` para o objeto que existe e não é commit; o ausente e o commit sem pai seguem com o texto de antes, que manda `git fetch`.
- **Corpus real:** na cópia, `71963f5e`, `87bdb853` e `4f3be2c7` são blob e `713545fe`, `31623492` e `2fbbac8e` são commit; o `forge-check pr v049 --previo --base develop` da branch sai rc=0 só com os avisos de parecer ausente, e o vigente sai rc=1 em `parecer conferido 71963f5 e mais 2`.
- **Mutantes:** as três specs `tests/mutantes/v049-hist-parecer-sha-nao-commit*.json` cobrem uma guarda por linha mudada (cache, falha do diff, modos, as três condições da marca, as três do alvo, posição, exclusão da correção, tipo e dica, K-156 e ilegível). As specs antigas realinhadas (`revisor-wt-e6a-1`, `revisor-wt-e6a-3-2`, `v0479-trilha-forge-check-3`) mantêm a mesma guarda sobre o texto novo.
- **Escopo e tamanho:** só a leitura, como pede a E1.2808 (a escrita fica no PR-2); 71 linhas a mais e 16 a menos em `bin/forge-check`, 1 em `bin/forge-testes` (E1.2820), dentro do teto H1. Fragmento em `changelog.d/`, sem `CHANGELOG.md` nem versão. Commits em Conventional Commits, cada um com a etapa.
- **A15** (replace refs) fora do escopo, como o modelo diz.
- **QA e segurança:** pareceres próprios; não refeitos.

## Provas rodadas
- `python3 -I tests/test_hist_parecer_sha_nao_commit.py` no head, ambiente limpo: `Ran 15 tests` · `OK`.
- `bin/forge-mutante --processos 1` nas três specs do pedido: 18 de 18 `morreu` (`bin/forge-check:2974` a `:3034`), rc=0.
- `gh pr checks 1589`: verdes no head fora `bateria (espera parecer)` e `catraca (espera rótulo)`; o `catraca` em fail é o da conferência anterior ao rótulo, e `catraca (conferência)` passou.

## Parecer
Aprovado. A leitura única honra a correção só pelo vínculo do blob com o commit que o grava, na posição da linha corrigida, e mantém a falha fechada em todo outro caso; cada ataque de leitura do modelo (A1 a A8, A13, A14) tem teste de comportamento e mutante que morre. Os dois recomendados viram cartão depois do merge.
