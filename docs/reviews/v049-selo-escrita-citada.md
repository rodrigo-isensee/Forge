---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-escrita-citada
commit: b2d73441fd954b0c2a6791410b25f073cdbd7f48
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1536, selo não barra o que está só citado no brief de volta; revalidação E1.2414)

Revalidação (H3) da volta E1.2413 sobre o head `b2d73441fd95`. Delta lido: `forge-check parecer delta docs/reviews/v049-selo-escrita-citada.md`, intervalo `2a068b9fd84e..b2d73441fd95`, no domínio `bin/forge-check`, `changelog.d/v049-selo-escrita-citada.md`, as 3 specs de `tests/mutantes/` tocadas, `tests/test_brief_ej34_sonda.py` e `tests/test_brief_sonda_escrita.py`. Fora do delta nada foi relido.

## O A1 anterior
Resolvido. `citacoes_do_brief_de_volta` (bin/forge-check:10362) agora só tira da escrita a linha de sonda, e só com `--ref` e `Volta-de:`; a linha de achado não sai mais pelo formato, só pareada com o parecer lido da ref (`achados_do_pedido`, sem mudança). O achado com texto alterado volta a ser barrado (`test_achado_com_texto_alterado_segue_barrado`; no EJ 34, `test_recomendado_com_texto_alterado_ou_caminho_na_decisao_segue_barrado`, que também traz de volta o caso da decisão do recomendado). A chamada sai de `conferir_brief` para `avaliar_brief` (bin/forge-check:10907), que tem a `ref`; o efeito na escrita é o mesmo do refactor anterior.

## Testes e mutantes
Os testes que fixavam o achado só citado como livre passaram a afirmar rc 1 e `escrita: barrada` (sem --ref, sem Volta-de, parecer de outro pedido, parecer com problema). A classe nova `EscritaForjadaNaVolta` reproduz as sondas S1 a S3 da revisão de segurança. `CitacaoDoPR1533` passa a gerar o brief de volta com os pareceres na ref e afirma rc 0 com as linhas reais do 1232, e a `- arquivos:` e a linha comum seguem barradas. A spec `v049-selo-escrita-citada.json` caiu para 4 mutantes, um por guarda da função nova e da chamada; a `v048-brief-achado-escrita.json` volta a ser igual à da base.

## Verificação local
- `python3 -m unittest tests.test_brief_sonda_escrita tests.test_brief_ej34_sonda`: 36 testes, OK, no head b2d73441fd95.
- `bin/forge-mutante tests/mutantes/v048-brief-achado-escrita.json` (spec igual à da base, fora do job do diff, com os nomes de teste trocados no delta): M1 a M6 morreram.
- O job `mutação (specs do diff)` das specs `v049-selo-escrita-citada.json`, `v0481-brief-sonda-escrita.json` e `v0481-brief-sonda-escrita-2.json` está verde no head; não rerrodei.

## Parecer
Aprovado. A volta fecha o A1 e aperta o afrouxamento: o achado só sai da escrita pareado com o parecer lido, e sem `--ref` nada sai pelo formato. Os testes afirmam a recusa em cada ramo, e os mutantes das guardas novas morrem.

- ci: b2d73441fd954b0c2a6791410b25f073cdbd7f48 verde
gh pr checks 1536 no head: suíte 10/10, instalação, mutação das 3 specs do diff, teto de pulados, catraca (conferência) e bateria (pareceres) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, e `catraca` vermelha pela falta do rótulo do dono.
