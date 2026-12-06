---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: a62a6dd60bb7a472a7bf3de390f866c18910fd59
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.727, revalidação E1.739), PR 1281, motivo do teto visível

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

## Achados
- A2 (bloqueante) bin/forge_tamanho.py:86 · Regressão do delta: dentro de um bloco HTML (`<div>`), a crase não forma código e `<!--` abre um comentário que o GitHub esconde. O CODIGO_INLINE apaga essa abertura, e a linha do teto escondida libera o PR (S1). No 80270cb0, a mesma entrada dava False. Falta um teste com esse corpo.
- A3 (recomendado) tests/mutantes/v049-teto-motivo-visivel-2.json:75 · O TMV-M16 (re.S no CODIGO_INLINE) saiu como não provado, mas a sonda S2 o mata: com re.S, o corpo da S2 dá True, e o GitHub renderiza só a primeira linha. Vale escrever o teste e devolver o mutante.

## Sondas
- S1 · tem_motivo('<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n', 180) no head a62a6dd6, e o corpo no gh api markdown (gfm) · espera: False (render: só o div com uma crase, sem a linha) · obtido: True (no 80270cb0: False)
- S2 · tem_motivo('a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n', 180) com o CODIGO_INLINE em re.S (TMV-M16), e o corpo no gh api markdown (gfm) · espera: False (render: só o parágrafo a `b) · obtido: True; no head sem mutante: False

## Parecer
Reprovado no head a62a6dd6. O delta fecha o A1 da rodada 1, a troca das specs antigas não enfraquece nenhum mutante (todos morrem) e o CI do Revisar-sha está verde.

A correção do A1, porém, trouxe uma regressão provada (A2). O código inline é lido fora de contexto: uma abertura de comentário dentro de um bloco HTML some antes da busca, e a linha que o leitor não vê volta a liberar o teto do H1.

O ajuste fica com o autor, com um teste que use a entrada da S1. Sugestão: não tratar como código a crase que está dentro de um bloco HTML, ou tirar o que o `INVISIVEL` esconde antes e proteger só a abertura que fica fora dele.

O A3 não bloqueia: vira cartão, ou entra na mesma volta junto com o teste da S2.
