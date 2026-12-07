---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: b0ae46b8d50c73179789bbbe3a06fcdd4d705a4c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.727, revalidações E1.739 e E1.763), PR 1281, motivo do teto visível

## Rodada 1 (E1.727, head 80270cb0)
Escopo: diff `e098df6c..80270cb0`, da merge-base com a develop até o Revisar-sha. O Base-sha do brief, `3f1c3735`, é ancestral de `e098df6c`; o que fica entre os dois é o PR 1279, que já está na develop. São 4 commits (`2fc9b25c`, `461325e1`, `c0c83d11` e `80270cb0`) em 7 arquivos: `bin/forge_tamanho.py`, `tests/catraca.py`, os testes, 3 specs de mutante e o changelog.

- ci (rodada 1): 80270cb0048bf8b08a41c21a918f7d2ce21d4e09 verde (run 47606373800 e catraca 47606373792; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, ADR 0008).
- Os testes de `2fc9b25c` falham com o código de `e098df6c` (`FAILED (failures=6)`) e passam no head.
- Os mutantes TMV-M1 a M4, M6 (`v048-f5-tamanho-resto.json`) e M17 (`v0474-h1-ferramenta.json`) foram rodados à mão porque a máquina estava acima do teto: todos morreram. `--cobertura` e `--conferir --base e098df6c` deram rc=0.
- Leitura: `linha_de_motivo` é a fonte única da linha do motivo, usada por `tem_motivo`, `falta_de_motivo`, `recusa_de_abertura`, `forge_pronto` e pela catraca. A regex do comentário sem fechamento só recusa a mais. A isenção de `tests/catraca.py` é legítima. Os testes verificam comportamento. Os itens do Entregar batem com os commits.
- Veredito: aprovado, com o A1 (recomendado): `<!--` em código inline apagava o resto do corpo, o que só recusa a mais.

## Revalidação (E1.739, head a62a6dd6, voltas 1 e 2)
Delta lido, pela saída de `forge-check parecer delta docs/reviews/v049-teto-motivo-visivel.md`: intervalo `80270cb0..a62a6dd6`. No domínio:
- `bin/forge_tamanho.py` (+32/-8): `LINHA_DE_MOTIVO`, `CODIGO_INLINE`, `INVISIVEL`, `DESTINO_DE_LINK`, `LETRAS_EM_BRANCO`, `corpo_visivel`, `motivo_visivel` e `linha_de_motivo`;
- `tests/test_forge_tamanho.py` (+47, 3 testes);
- as 4 specs de mutante.

Já lidos e não tocados pelo delta: `tem_motivo`, `falta_de_motivo`, `recusa_de_abertura`, `forge_pronto` e `tests/catraca.py`. O commit `d616503f`, depois do Revisar-sha, traz só o parecer da segurança.

- ci: a62a6dd60bb7a472a7bf3de390f866c18910fd59 verde
  - Run 47631772432 (CI, headSha a62a6dd6, `completed success`) e run 47631772479 (Catraca, `completed success`). O head atual do PR, `d616503f`, só soma o parecer da segurança. Nele falham só `bateria` e `bateria (pareceres)`, que esperam os pareceres, e `catraca (espera rótulo)` espera o rótulo do dono.
- Testes afetados no head: `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` dá `Ran 62 tests`, `OK`.
- Mutantes: rodei `bin/forge-mutante <spec>` no head. Morreram:
  - TMV-M1 a M4, TMV-M9 a M15 e TMV-M17;
  - M1 a M7 e M17 de `v0474-h1-ferramenta.json`;
  - M1 a M6 de `v048-f5-tamanho-resto.json`.
  - `--cobertura --base 80270cb0`, rc=0: as linhas 92 e 100 estão cobertas. `--conferir --base e098df6c`: "o trecho de cada spec do diff está no lugar".
- Troca das specs antigas (`d59030be`), conferida uma a uma; nenhum mutante ficou mais fraco e todos morrem:
  - o M5 tirava o `\S` do motivo; agora tira o `motivo_visivel`, que faz o mesmo papel na fonte nova;
  - o M17 segue trocando `corpo or ""` por `corpo`;
  - o M6 e o TMV-M3 continuam anulando o `>= total`;
  - o TMV-M1 tirava o comentário; agora tira o `corpo_visivel` inteiro;
  - o TMV-M2 tira o `\Z` da mesma alternativa.
- O A1 da rodada 1 está fechado: `test_abertura_de_html_em_codigo_inline_e_texto` cobre `<!--`, `<?`, CDATA e a aspa de atributo em código inline. Só que a correção abre o caminho inverso (A2). O `CODIGO_INLINE` roda antes do `INVISIVEL` e não sabe em que bloco está. Dentro de um bloco HTML do GFM, a crase não forma código e `<!--` abre um comentário de verdade. O código apaga essa abertura antes da busca, e a linha escondida volta a liberar o teto. No head 80270cb0, a mesma entrada dava False: é regressão do delta.
- O TMV-M16 saiu da spec em `a62a6dd6` porque, segundo o commit, nenhum teste prova o código inline que atravessa a linha. Ele não é equivalente: a sonda S2 o mata (A3).
- Tamanho (H1): +32/-8 em `bin/forge_tamanho.py`, abaixo do teto; segue um comportamento só.

## Revalidação (E1.763, head b0ae46b8, volta 4)
Delta lido, pela saída de `forge-check parecer delta docs/reviews/v049-teto-motivo-visivel.md`: intervalo `a62a6dd6..b0ae46b8`. No domínio:
- `bin/forge_tamanho.py` (+15/-6): `BLOCO_HTML` novo, `corpo_visivel` com o `split` por bloco HTML, definição de link com escape e em contêiner, e `DESTINO_DE_LINK` com o link por referência;
- `tests/test_forge_tamanho.py` (+34, 2 testes);
- `tests/mutantes/v0474-h1-ferramenta.json` (o `de` da guarda do corpo ausente, na linha 93) e as specs novas `v049-teto-motivo-visivel-3.json` e `-4.json`.

- ci: b0ae46b8d50c73179789bbbe3a06fcdd4d705a4c verde
  - Run 47650245346 (CI, `completed success`) e run 47650245304 (Catraca, `completed success`), os dois no headSha b0ae46b8; `gh pr checks 1281` todo verde, e2e (instalação) incluso.
- Testes afetados no head: `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` dá `Ran 64 tests`, `OK`.
- Mutantes: o `bin/forge-mutante` recusou pela carga da máquina (load1/nproc no teto), então apliquei cada troca à mão, uma por vez, e rodei os testes declarados. Morreram todos os de `v049-teto-motivo-visivel-3.json` (8) e `-4.json` (2) e a guarda do corpo ausente de `v0474-h1-ferramenta.json`; a ordem do dono da volta 4 (o `de` dessa guarda) está cumprida.
- A3 fechado: o mutante do `re.S` no código inline voltou à spec `-3.json`, e `test_crase_em_bloco_html_nao_e_codigo` traz o corpo da S2.
- A2 fechado só na margem: o corpo da S1 dá False. Mas o `BLOCO_HTML` (linha 23) só reconhece o bloco que abre com até 3 espaços. No item de lista (`- <div>` ou `1. <div>`), o GitHub abre o mesmo bloco HTML (S3, S4), e o código o lê como texto: a crase apaga o `<!--`, e a linha escondida libera o teto. No 80270cb0 dava False: é a mesma regressão do A2, agora no contêiner. O delta já trata o contêiner na definição de link, mas não no bloco HTML.
- Tamanho (H1): +15/-6 no código, abaixo do teto; segue um comportamento só.

## Achados
- A4 (bloqueante) bin/forge_tamanho.py:23 · O BLOCO_HTML só vê o bloco HTML na margem (até 3 espaços). No item de lista (`- <div>`, `1. <div>`) o GitHub abre o mesmo bloco e esconde a linha depois de `<!--`; o código lê a crase como código, apaga a abertura e libera o teto (S3, S4). No 80270cb0: False. Resto do A2; falta teste com esse corpo.

## Sondas
- S1 · tem_motivo('<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n', 180) no head a62a6dd6, e o corpo no gh api markdown (gfm) · espera: False (render: só o div com uma crase, sem a linha) · obtido: True (no 80270cb0: False)
- S2 · tem_motivo('a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n', 180) com o CODIGO_INLINE em re.S (TMV-M16), e o corpo no gh api markdown (gfm) · espera: False (render: só o parágrafo a `b) · obtido: True; no head sem mutante: False
- S3 · tem_motivo('- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n  -->\n  </div>\n', 180) no head b0ae46b8, e o corpo no gh api markdown (gfm) · espera: False (render: só o li com o div e uma crase, sem a linha) · obtido: True (no 80270cb0: False)
- S4 · tem_motivo('1. <div>\n   `<!--`\n   teto: excedido, 180 linhas, x\n   -->\n   </div>\n', 180) no head b0ae46b8, e o corpo no gh api markdown (gfm) · espera: False (render: só o li com o div e uma crase, sem a linha) · obtido: True

## Parecer
Reprovado no head b0ae46b8. O CI do Revisar-sha está todo verde, os testes afetados passam, os mutantes declarados no delta morrem e a ordem do dono da volta 4 (o `de` da guarda do corpo ausente) está cumprida. O A3 fechou, e o A2 fechou para o bloco HTML na margem.

O A2 segue aberto no contêiner (A4): o `BLOCO_HTML` não vê o bloco HTML que abre no item de lista, e a linha que o leitor não vê volta a liberar o teto do H1 (S3, S4).

O ajuste fica com o autor, com um teste que use os corpos da S3 e da S4. Sugestão: aceitar, antes do `<` do `BLOCO_HTML`, o mesmo prefixo de contêiner que a definição de link já aceita no `INVISIVEL` (citação, item de lista com ou sem número), o que só barra a mais. Na citação, o corpo análogo já dá False hoje porque a linha do motivo não aceita o `>`.
