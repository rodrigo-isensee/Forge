---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: 82b2f3e848888f627e3f5d1f032ee0f0e2146160
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048

Review do PR 1099 (E14.1052; revalidação da volta 1, E14.1063; da volta 2, E14.1114; da volta 3, E14.1207), só o diff contra a `develop` (Base-sha e71f97ba..82b2f3e8): `bin/forge-check` (`linhas_de_entrega`, `parecer_ancorado`, `parecer_sem_peso`, `reprovado_na_branch`, `reprovados_escondidos` e o uso no `cmd_pr`), testes em `tests/test_conferencia_dois_pedidos.py`, mutantes em `tests/mutantes/v048-entrega-pareceres-certos{,-2,...,-9}.json`, mutantes antigos realinhados, a medida do corpus em `tests/apoio_volta_unica.py` com a prova em `tests/provas/v0479-corpus-custo.md` e o fragmento `changelog.d/v048-entrega-pareceres-certos.md`.

## Achados
- A2 (recomendado) bin/forge-check:3594 · `reprovado_na_branch` segue no `parecer_sem_peso` e recusa ali a volta legítima do portão não exigido; a volta 3 a deixa passar pelo ramo da autoria (teste `test_revisor_regrava_o_reprovado_como_aprovado_passa`). Falha fechada e redundante com `reprovados_escondidos`; vira cartão.

## Revalidação (volta 3)
Delta lido: `forge-check parecer delta docs/reviews/v048-entrega-pareceres-certos.md`, intervalo c41ea54f..82b2f3e8; no domínio `bin/forge-check`, `changelog.d/v048-entrega-pareceres-certos.md`, `tests/apoio_volta_unica.py`, `tests/mutantes/t1-conf-escopo.json`, `tests/mutantes/v048-entrega-pareceres-certos-{2,5,6,7,8,9}.json`, `tests/provas/v0479-corpus-custo.md`, `tests/test_conferencia_dois_pedidos.py` e `tests/test_reval_delta.py`.

Na volta 2 eu aprovei sem bloqueante; os bloqueantes abertos eram o A3 da segurança e o A1 do QA, e este delta é o conserto deles.

- **O conserto único da segurança** (docs/security/v048-entrega-pareceres-certos-caminhos.md). `reprovados_escondidos` (bin/forge-check:3545) lê a árvore do Base-sha e cada commit de `base_sha..head` que toca a pasta (subpastas e todos os nomes, C6 e C9), por um `git grep --all-match` de `reprovado` e da branch (`versoes_que_citam`, 3536), e decide pelo frontmatter (`branch:` igual e `pedido:` em `aceitos`, o que tira o prefixo `melhoria/x-outra`). `supera_o_reprovado` (3514) exige o mesmo `tipo:`, `branch:` e `pedido:`, o `commit:` sha igual ou descendente, o texto do head ausente da história até o reprovado (C7, também sem registro) e, com registro, a autoria do papel no caminho e depois da do reprovado. A entrega o chama uma vez por tipo, fora da lista do diff (3879, C5); o `pr` o chama para todo tipo, exigido ou não, desde o merge-base (`reprovados_escondidos_do_pr`, 2287; C8, e a catraca pelo `cmd_pr`). O `nao_exigidos_que_nao_aprovam` pede a autoria do aprovado (2495, C8) e o `anexo_implicito` só vale sem registro (3389, C4). Falha fechada em cada git: `merge-base`, `rev-list`, `grep` acima de 1, `rev-parse` e `show`.
- **Os 10 caminhos, um teste cada.** Na classe `ReprovadoEscondido`: C1 (S7, S8, S5 sem M2), C2 (S12, S12b), C3 (S14), C4 (S13 e o S4 com `pedido:` do slug), C5 (S9), C6 (S10, S10b, S10c), C7 (S11 com e sem M2, replay no mesmo commit, replay de ramo lateral, D1), C8 (S15 e o reprovado do par release no head). Na `ReprovadoNaBase`: C9 e a variante do `checkout` do C5. O C10 fica fora, como cartão, pela lista. Cada teste confere o comportamento (rc e linha da entrega ou do `pr`), não o texto da fonte. O corpus de legítimos tem os 6 casos da lista e mais: o revisor que vira o veredito no mesmo `commit:` (AQ-5), o que reescreve o próprio reprovado, o `contrato: 0` (D2a, D2b) e o documento sem frontmatter.
- **A1 do QA (EPC-M15).** `test_c9_veredito_trocado_pega_o_reprovado_no_base_sha` põe o reprovado só na árvore do Base-sha; o EPC-M15 ganhou esse teste e morre.
- **À vista.** O atalho "há reprovado do mesmo pedido no head" (3573) não deixa forjar: dois pareceres do mesmo portão e pedido com vereditos diferentes caem no `pareceres_divergentes` do `pr`.
- **Tamanho.** O PR soma 200 linhas em `bin/` e declara `teto: excedido, 200 linhas, ...` no corpo: separar a entrega do `pr` deixa um dos dois aceitando o reprovado que o outro recusa, e os testes de C5, C6 e C8 ficam vermelhos. É o motivo exigido pelo H1, e a ordem do dono de 01/12 manda fechar a lista toda de uma vez.
- **As duas decisões do pedido.** DECISÃO DO DONO 01/12 17:26 (docs/pedidos/v048.md:423) autoriza o custo acima de 0,5% com as duas reduções, que estão no código: o grep das 4 pastas num só, no `pr` (2291), e a parada no grep vazio (2292 e 3555). DECISÃO DO DONO 01/12 17:56 (linha 424) aceita a medida nova (6047 subprocessos e 6718820 passos). DECISÃO DO TIME 01/12 18:07 (linha 3022) calibra pelo CI: 6719472 no run 46743466868 menos 460 de um nível do tmp dá 6719012, ou +192 passos (0,003%), dentro da alçada do time (até 0,5%). O `MEDIDA_DO_CORPUS` e a prova batem com as duas. A hipótese da diferença está escrita como não confirmada: não é achado.

## Parecer
Aprovado no meu domínio: o delta fecha o A3 da segurança e o A1 do QA pelos caminhos C1 a C9, com um teste por caminho e um mutante por guarda nova, sem afrouxar nada. A medida do corpus segue as duas decisões. O veredito dos caminhos é da segurança, que não refaço.

Rodei, no head 82b2f3e8, na minha cópia:
- `python3 -m unittest tests.test_conferencia_dois_pedidos tests.test_reval_delta`: "Ran 102 tests in 275.611s · OK".
- `bin/forge-mutante --cobertura --base c41ea54f...`: toda linha de guarda mudada aparece como "coberta" (2284, 2291, 2296, 2495, 3389, 3510 a 3574, 3879, 3909).
- `bin/forge-mutante --processos 1 --base c41ea54f... tests/mutantes/v048-entrega-pareceres-certos-{5,6,7,8,9}.json`: os 34 mutantes, de EPC-M27 a M60, "morreu", rc 0. Os M52, M53 e M54 morrem por erro do teste declarado.
- `--ids EPC-M15` (-2.json) e `--ids M16` (t1-conf-escopo.json), realinhados: "morreu".

CI (`gh pr checks 1099`; `gh run view 46747517870`: headSha 82b2f3e8, conclusion success): verdes as 10 partes da suíte (3.12), `teto de pulados (python 3.12)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, `bateria (espera parecer)`, `instalação (python 3.14)`, `árvore já provada na develop`, `catraca (conferência)` e `catraca (espera rótulo)`. Pendentes só o `bateria (espera parecer)` e o `catraca (espera rótulo)` dos portões, que esperam o parecer e o rótulo e ficam fora do G3.

- ci: 82b2f3e848888f627e3f5d1f032ee0f0e2146160 verde
