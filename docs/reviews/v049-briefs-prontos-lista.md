---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-briefs-prontos-lista
commit: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 E1.1520, PR 1398 (B1 de vagas cheias: lista de briefs prontos)

- ci: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6 verde

`gh pr checks 1398` no head 07ad30f2 (runs 48862335645 e 48862335492, `headSha` conferido, conclusão `success`): suíte 1/10 a 10/10, instalação, bateria (passos, pareceres, python 3.14, verificações longas, suíte verde), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.

## Revalidação no head 07ad30f2 (E1.1587)
Delta lido: `forge-check parecer delta docs/reviews/v049-briefs-prontos-lista.md` (intervalo `7bb3f7e8..07ad30f2`, sem o que veio da base) traz só `bin/forge-testes`. O merge da `develop` (81d90b04) não tocou o item: `git diff origin/develop 07ad30f2 -- bin/forge-testes` mostra só a linha `"test_forge_estado_briefs"` do item no `FORGE_CHECK`; os nomes novos no diff do delta (`test_arquivar_historico`, `test_selo_confere_cobre`, `test_mutante_vez_na_pasta`) vêm da `develop`. `bin/forge_estado.py`, `tests/test_forge_estado_briefs.py`, os dois JSON de mutantes do item e o fragmento de changelog estão iguais a 7bb3f7e8, então a mutação não se refaz. `bin/forge-testes --listar bin/forge-check` ainda traz `test_forge_estado_briefs`; teste do item na cópia: `Ran 13 tests ... OK`. A1 e A2 seguem como estão.

Rodada anterior, no head 7bb3f7e8 (run 48676181023, `headSha` conferido): suíte 1/10 a 10/10, instalação, bateria (passos, python 3.14, verificações longas), catraca (conferência) e teto de pulados em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.

## O que foi lido
Diff `34899e71..7bb3f7e8` (6 arquivos): `bin/forge_estado.py` (+42: `briefs_prontos`, `lista_de_briefs`, `gravar_briefs_prontos`, `SELO`, `CONFERIDA`, teto 64), `tests/test_forge_estado_briefs.py` (13 testes), `tests/mutantes/v049-briefs-prontos-lista.json` e `-2.json` (9 mutantes), uma linha no `FORGE_CHECK` de `bin/forge-testes` e `changelog.d/v049-briefs-prontos-lista.md`. Regras "leitura" do `docs/engineering/praticas.md` que o diff alcança: nomes e duplicação, regras com ID e ADRs. Nada ligado no `bin/forge-check` (busca por `briefs_prontos|gravar_briefs_prontos|lista_de_briefs` em `bin/` e `hooks/`: só a definição), como o brief pede.

## Conferência pedida
- **Seis casos do desenho (B1):** 1 selado vira item (`test_1`); 2 conferida da etapa depois do selo tira, antes do selo não (`test_2_*`); 3 disparado sai, lixo na lista ignorado (`test_3`); 4 nome fora da `NOME_SEGURO_DE_BRIEF` fica fora (`test_4_*`); 5 ordem do selo entre pedidos e último selo vale (`test_5_*`); 6 gravação (`test_6_*`). Teste em commit anterior ao código (a881f873 antes de ada9ba84).
- **Desvio `historicos` como par `(linhas, entregue)`:** aceito. Mantém o `forge_estado` sem git nem leitura de pedido; a decisão "a conferida é da etapa do brief" fica com o forge-check, que conhece a `Branch:` e o git, quando o B1 for ligado.
- **AR-14:** `SELO` + `nome_seguro.fullmatch` equivale à `BRIEF_SELADO` (`bin/forge-check:11640`) e `CONFERIDA` é a mesma forma da `ENTREGA_CONFERIDA` (`:1971`); os testes `test_4_ar14_*` e `test_ar14_*` comparam linha a linha com as regex do forge-check, inclusive espaço inicial, maiúscula no hash, hash curto e hora de um dígito.
- **Gravação:** pelo `gravar_privado` (atômica, 0600), `versao`, `gravado_em` inteiro, teto de 64, sem temporário sobrando; sem pasta de estado ou com `None`, nada.
- **Guardas e mutantes:** guardas em 140, 143, 144, 148, 154, 159 e 161, cada uma com mutante (M1/M9, M2, M3, M4, M5, M6/M8, M7); 9 de 9 mortos no log do Controlador (`/root/.forge-contrib/mutante-1398.log`, rc=0).
- **M5 e M8 com "(erro)":** aceitos como mortos. O M5 tira o `lista_de_prs is None` e o M8 tira o `caminho and`: sob eles, o caminho `None` chega a `None.with_name` e `None.parent` e sobe `AttributeError`. Essa queda é exatamente o defeito que as duas guardas evitam (o `status` sai com rc 0, sem erro), e o teste declarado a pega pelo comportamento, não pelo texto da fonte; erro do teste conta como detecção.
- **Tamanho:** +42 de código em `bin/forge_estado.py` e 1 em `bin/forge-testes`, dentro do teto de 150 (H1), um comportamento.
- Teste do item rodado na cópia: `python3 -m unittest tests.test_forge_estado_briefs` → `Ran 13 tests ... OK`.

## Achados
- A1 (recomendado) bin/forge_estado.py:135 · `disparados` com `caminho` ou `sha256` não hasheável (lista) sobe TypeError no set; sondado: `{"caminho": ["x"]}` → `unhashable type: 'list'`. Filtrar por `str` antes do set quando o H1 gravar o anel, já que o arquivo vem de disco.
- A2 (recomendado) bin/forge_estado.py:5 · o docstring do módulo segue dizendo "A única escrita (F4...)", e agora há duas (a `briefs-prontos.json`); trocar por "As escritas".

## Parecer
Aprovado. Faz o que a etapa B1 pede, sem ligar no forge-check; contratos iguais aos do forge-check (AR-14) com teste de paridade; cada guarda com mutante morto por comportamento; CI do head verde. Os dois achados são recomendados e viram cartão depois do merge.
