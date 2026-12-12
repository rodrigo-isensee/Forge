---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-briefs-prontos-lista
commit: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049 E1.1522 (PR 1398, B1 das vagas cheias), revalidação por delta

- ci: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6 verde

Volta por delta (`R-REVIEW`): a rodada anterior (aprovado no head `7bb3f7e8`, commit `bebc575f`) fica no git e não é recopiada.

## Gatilhos
Gatilhos: arquivo de estado novo lido por hook (briefs-prontos.json, lido sem rede pelo vigia na peça H2)

## Delta lido
- `forge-check parecer delta` (intervalo `7bb3f7e8..07ad30f2`, sem o que veio da develop `81d90b0`): no domínio, só
  `bin/forge-testes`. O head é o merge da develop (`07ad30f2`, pais `d1f8ec65` e `81d90b04`).
- `git diff 81d90b04 07ad30f2 -- bin/forge-testes`: uma linha só, `"test_forge_estado_briefs"` no `FORGE_CHECK`, a mesma da
  rodada anterior; o resto do diff do delta é o que a develop trouxe (`test_arquivar_historico`, `test_selo_confere_cobre`,
  `test_mutante_vez_na_pasta`), preservado na resolução do merge. Só acrescenta teste à seleção local; nada sai do mapa.
- Código revisado intacto: `git diff 7bb3f7e8 07ad30f2` vazio em `bin/forge_estado.py`, `tests/test_forge_estado_briefs.py`
  e nos dois arquivos de `tests/mutantes/`; o diff de `bin/forge_estado.py` contra a base tem o mesmo sha256 antes e depois do
  merge. A develop não tocou `bin/forge_estado.py` (só `bin/forge-check`, +119) e segue sem chamador de `briefs_prontos`,
  `lista_de_briefs` ou `gravar_briefs_prontos` fora do módulo.

## Achados anteriores
Nenhum achado na rodada anterior; as duas notas para a peça H2 (revalidar nome e hash na leitura; tratar `TypeError` de
`disparados` malformado como "não verificável") seguem valendo para o H2 e não são achado deste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, `git diff`, `gh pr checks 1398` (head `07ad30f2`: tudo verde,
instalação inclusa, fora `bateria (espera parecer)`, que espera este parecer). Sem suíte nem mutação nesta etapa.
