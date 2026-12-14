---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 047a762391abd5f951dc6ee4b234731558ff8814
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1897, E1.1918, E1.1930), PR 1446, forge-fechar --esperar-pareceres

## Rodada 1 (E1.1897, head 0deee7c3)
Escopo: diff `77207233..0deee7c3`, 2 commits (`7599f2fd`, `0deee7c3`), 9 arquivos: `bin/forge-fechar` (+81/-3, 64 linhas de código fora comentários, dentro do teto H1), `tests/test_fechar_esperar_pareceres.py` (novo, 20 testes), `tests/test_fechar.py` (o `gh` falso recusa `--admin`), 4 specs de mutantes (31 mutantes) mais a M1 de `v049-fechar-trava-orfa.json`, e o fragmento do changelog. Depois de `0deee7c3` a branch tem só `71269cc2`, commit só do parecer de segurança. Desenho de referência: `staging/architect-1887/desenho.md` revisto (E1.1892).

- ci: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8 verde
  - Run 49166254313 (CI, head 0deee7c3) `success`: suíte 1 a 10, verificações longas, passos, pareceres, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` `pass`; catraca 49166356150 `success`.
- Contagem por severidade: 1 bloqueante, 2 recomendados.
- Ferramentas (citadas, sem refazer a leitura): `forge-mutante --conferir --base 77207233` rc 0 (trechos no lugar); `--cobertura --base 77207233` rc 0 (só as linhas 215 e 228, texto sem guarda); `shellcheck bin/forge-fechar` limpo. O `forge-mutante` com SPEC recusou por carga (load1/nproc 1.00, rc 2); rodei à mão, com `PYTHONDONTWRITEBYTECODE=1`, os 24 não equivalentes (E1 a E15, E20 a E24, E26, E27, E30, E31) e a M1: todos mortos pelo teste declarado, com a linha de base verde no mesmo modo. Os 7 equivalentes (E16 a E19, E25, E28, E29) trazem motivo plausível (leitura inalcançável ou corrida que o passo seguinte pega).
- Leitura:
  - Desvio do desenho §2.1: o `--previo` saiu (o teste PREVIO-vaza o proíbe no forge-fechar) e virou leitura da saída do `forge-check pr` por `so_parecer_ausente`. A troca é fechada: só linhas de ausente do pedido exato esperam; qualquer outra linha, ou rc 1 sem linha, para. Aceito; o PR deve dizê-lo (A3).
  - O avanço do head segue o §2.3 (ancestralidade, um pai por commit, lista fechada A/M 100644) nos 3 modos do 2b, com compare-and-swap no `update-ref`; testes de comportamento para A1 (i) a (vi), A2, A3, A4 e A5, e cada guarda tem mutante.
  - Itens do Entregar do E1.1888 e da volta E1.1902 batem com os commits.
- Achados da rodada 1 (todos fechados na rodada 2):
  - A1 (bloqueante) bin/forge-fechar:2397 · a lista aceitava só docs/<pasta>/<pedido>.md; o parecer real é docs/<pasta>/<branch-sem-prefixo>.md (pedido no frontmatter), e o 1.º parecer parava a espera. O falso do `forge-check` (tests/...:32) e o `parecer()` (:56) repetiam o erro, e o teste ficava verde com o defeito (checklist 12). Sonda S1: acao(1) gravando docs/reviews/x.md (`pedido: p1`, aprovado) na branch melhoria/x, `forge-fechar p1 --ref melhoria/x --esperar-pareceres --espera 20` · espera: avança e segue esperando · obtido: rc=1, "fora de parecer do pedido (A 100644 docs/reviews/x.md)", merges=[].
  - A2 (recomendado) tests/test_fechar_esperar_pareceres.py:32 · o falso escolhia o parecer pelo nome do arquivo; o real o escolhe pelo `pedido:` do frontmatter.
  - A3 (recomendado) corpo do PR 1446 velho (contagem de mutantes, "prévia reprovada", desvio do §2.1 sem registro).

## Rodada 2 (E1.1918, head f6de9eed), delta lido (0deee7c3..f6de9eed)
Li só o delta que o `forge-check parecer delta` aponta (`revalida: sim`): o código está só em `f6de9eed` (`bin/forge-fechar` +8/-5, 2 linhas de código e comentários; `tests/test_fechar_esperar_pareceres.py`; a spec nova `tests/mutantes/v049-merge-esperar-pareceres-5.json`); `71269cc2`, `4c109f00` e `4dde64c9` são só pareceres. Depois de `f6de9eed` o remoto tem só `ac504a71`, que muda só `docs/security/v049-merge-esperar-pareceres.md` (parecer). O resto ficou como lido na rodada 1.

- ci: f6de9eed56f5be3ee2c1714f79f75fd85b3c1757 verde
  - Run 49169860779 (CI, head f6de9eed) `completed success`: suíte 1 a 10, verificações longas, passos, pareceres, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` `success`; catraca e `catraca (conferência)` `pass`. O run do `ac504a71` (49171043661, só parecer) roda à parte.
- Contagem por severidade: 0 bloqueantes, 0 recomendados.
- Ferramentas (citadas): `forge-mutante --conferir --base 0deee7c3` rc 0 (trechos no lugar); `--cobertura --base 0deee7c3` rc 0, cobertas `bin/forge-fechar:2388` (E36) e `:2400` (E32 a E35); `shellcheck bin/forge-fechar` limpo. O `forge-mutante` com SPEC recusou por carga (load1/nproc 1.00, teto 0.75); apliquei à mão, com `PYTHONDONTWRITEBYTECODE=1`, os 5 da spec `-5`, cada um com os testes declarados: E32 a E36 mortos (`FAILED`). Testes do item: `python3 -m unittest tests.test_fechar_esperar_pareceres` dá `Ran 20 tests`, `OK`.
- A1 fechado: `bin/forge-fechar:2400` aceita também `docs/{reviews,qa,security,devops}/<branch sem o prefixo>.md` (A ou M, 100644), com `nome_ref="${ref#*/}"` entre aspas no `case` (casamento literal, sem glob). A guarda de `:2388` faz o nome com barra cair no `<pedido>`, e o caso `melhoria/aceites/p1` não abre `docs/security/aceites/` (teste próprio, E36). O `test_a1_i` roda com os dois nomes (`x` e `p1`); a S1 virou o subteste `x`. Os ramos de falha pelo nome da branch têm teste: outro nome (`y.md`), executável, modo 120000, apagado e renome entre pastas (D + A).
- A2 fechado: o `forge-check` falso acha o parecer pelo `pedido:` do frontmatter de um `.md` do topo da pasta, como o real, e o `parecer()` grava o frontmatter.
- A3 fechado: o corpo do PR 1446 traz as 5 specs, os equivalentes, o desvio do §2.1 (sem `--previo`, por PREVIO-vaza) e os testes do E1.1916.
- O item do Entregar da volta (E1.1916) bate com o commit `f6de9eed`.

## Rodada 3 (E1.1930, head 047a7623), delta lido (21eede3b..047a7623)
Li só o delta que o `forge-check parecer delta` aponta (`revalida: sim`, `bin/forge-fechar` mudou): `8d92aadc` (`bin/forge-fechar` +3/-1, 1 linha de código; o teste; 2 mutantes novos em `tests/mutantes/v049-merge-esperar-pareceres-5.json`) e `047a7623` (`tests/test_reval_delta.py`, 1 linha em `CITACOES_CONHECIDAS`). Depois de `047a7623` o remoto tem só `39195e05` e `fd13376a`, que mudam só `docs/security/` e `docs/qa/` (pareceres). O resto ficou como lido nas rodadas 1 e 2.

- ci: 047a762391abd5f951dc6ee4b234731558ff8814 verde
  - Run 49173224582 (CI, head 047a7623) `completed success`; catraca 49173224563 `success`. No head fd13376a (só pareceres), run 49174842358 `success`, fora `bateria (espera parecer)`, que espera este parecer.
- Contagem por severidade: 0 bloqueantes, 1 recomendado.
- Ferramentas (citadas): `forge-mutante --conferir --base 21eede3b` rc 0 (trechos no lugar); `--cobertura --base 21eede3b`: `bin/forge-fechar:2390` coberta por 3 mutantes da spec `-5`; `shellcheck bin/forge-fechar` limpo. O `forge-mutante` com SPEC recusou por carga (load1/nproc 1.00, teto 0.75); apliquei à mão, com `PYTHONDONTWRITEBYTECODE=1`, os 2 mutantes novos da guarda de `:2390` (o `_` aceito no 1.º caractere; `true` no lugar do `!= README`), cada um com o teste declarado: os dois mortos (`FAILED (failures=2)`). Testes do item: `python3 -m unittest tests.test_fechar_esperar_pareceres` dá `Ran 21 tests`, `OK`.
- Leitura: `bin/forge-fechar:2390` aceita o nome da branch só na forma `^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$` e diferente de `README`; fora disso vale o do pedido. Fecha o A3 da segurança: `_modelo` e `README` (os que o `documentos` do `forge-check` pula, `bin/forge-check:414`) e o nome com barra caem no pedido. O teste novo cobre os 4 casos (`_modelo` em security e devops, `README` em reviews e qa) pelo ramo de falha, com subprocesso e um `setUp` por subteste (o `addCleanup` da base apaga cada pasta). O `forge-check` falso pula `README.md` e `_*` e confere `branch:` como o real (`branch_da_ref`), sem ficar mais frouxo que ele (checklist 12).
- O item do Entregar da volta (E1.1927) bate com os commits `8d92aadc` e `047a7623`.

## Achados
- A1 (recomendado) tests/test_reval_delta.py:128 · o comentário da linha nova ficou colado ao da anterior (`... como o real  # v048 E14.1029, volta 3 ...`), e a entrada `tests/test_conferencia_dois_pedidos.py` (:127) perdeu o seu; devolva o comentário v048 à linha 127.

## Parecer
Aprovado no head f6de9eed (rodada 2) e no head 047a7623 (rodada 3). O A1 da rodada 1 está fechado pela linha de `:2400` e pela guarda de `:2388`, com teste do ramo de falha e os mutantes E32 a E36, todos mortos; A2 e A3 fechados. Na rodada 3, o delta fecha o A3 da segurança na guarda de `:2390`, com teste do ramo de falha e os 2 mutantes novos dela mortos; o A1 da rodada 3 é recomendado e vira cartão depois do merge. CI do head verde fora do check que espera o parecer.
