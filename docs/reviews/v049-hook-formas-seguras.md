---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-formas-seguras
commit: b0c31b3171c56acf06093a6511092fcefd7b56d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (crase ou cifrão só citados no nível 0 não são destino opaco no hook conformidade, PR 1606)

Etapa E1.3006, brief v049-tech-lead-1492, head b0c31b31. É a 1.ª rodada, com o diff inteiro desde a base 5c7addc9. Contagem por severidade: 0 bloqueantes, 0 recomendados.

- ci: b0c31b3171c56acf06093a6511092fcefd7b56d4 verde

`gh pr checks 1606` no head b0c31b31 (run 50580497689): suíte 1/10 a 10/10, passos, verificações longas, instalação, catraca (conferência), árvore já provada e as duas specs de mutação do diff, todos verdes. Seguem pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Sondas

## Parecer
Aprovado. Primeiro conferi o head: `gh pr view 1606 --json headRefOid` deu b0c31b31, que é o Revisar-sha. A branch tem 4 commits do autor e um merge da develop.

- **Escopo:** o diff faz o que o cartão HOOK-CONFORMIDADE-FALSO-POSITIVO pede, na opção A do dono de 15/12. A palavra cujo `$` ou crase só aparece entre aspas simples, ou escapado, na linha como veio (nível 0) sai cedo do `destino_opaco`. O `so_citado` (hooks/conformidade.py:2378) consulta a `expansao_por_palavra`, que já existia. O nível do texto acompanha o `texto_da_linha` (:2819) e volta com ele no `finally` da releitura (:2768). O corte pelo `$` ou pela crase antes da chamada (:2394) evita reler a linha para o destino literal (volta 1, CORPUS-CUSTO-CONTADOR). Não sobrou mecanismo novo.
- **Leitura do critério:** a `expansao_por_palavra` dá o maior nível entre as ocorrências da palavra. Por isso, a mesma palavra também fora de aspas, ou entre aspas duplas, fica opaca. A palavra que a leitura não reproduz cai no padrão 2 (opaca), e Write e Edit, sem linha, seguem o caminho antigo. O nível maior que 0 nunca libera, e isso cobre o texto de `bash -c`, `eval` e `$(…)`.
- **O afrouxamento é real**, e o rótulo `afrouxa-regra: R-CONFORMIDADE` no título está certo. Antes, toda palavra de destino com `$` ou crase passava pela conferência do destino opaco. Agora a palavra literal pula essa conferência. O afrouxamento é estreito: o valor que passa é o texto literal que o bash entrega, e as regras do caminho já o conferiram. Pela medida do autor, nenhuma recusa nova apareceu e 12 de 2126 recusas reais passam a ser aceitas, nenhuma com efeito crítico. A decisão do rótulo é do dono.
- **Sondas próprias**, no hook do head e pelo harness de `tests/test_hooks.py`, como `forge:tech-lead`. Todas deram o esperado, e nenhuma prova bloqueante:
  - seguem recusados: `eval` com os argumentos entre aspas simples, `bash -c '…'` com crase dentro, `sh -c` com o destino em `"$0"`, `find -exec` com a crase citada, `.git/` literal com crase citada, a palavra citada e repetida fora de aspas ou entre aspas duplas;
  - segue recusado o descompasso de aspas por comentário (`true #'`, quebra de linha, `sed -i … ` com crase de verdade, quebra, `true #'`), e também as variantes `x#'` e here-string com aspa;
  - `xargs sed -i …` com a crase citada na here-string passa, mas aí o `xargs` entrega o texto literal e não há expansão.
- **Testes:** `python3 -m unittest` rodou `test_crase_so_citada_nao_e_destino_opaco` e `test_destino_sem_cifrao_nem_crase_nao_rele_a_linha` (2 testes, OK). O primeiro cobre as 6 formas seguras, os 14 ramos de recusa e o Write com `$` no nome. O segundo é teste de comportamento do custo, com contagem de chamadas, e não lê o texto da fonte.
- **Mutantes:** as specs `tests/mutantes/v049-hook-formas-seguras.json` (8 mutantes) e `-2.json` (1) declaram um mutante por operando das guardas novas em hooks/conformidade.py:2384, :2386 e :2394, e também na atribuição do nível em :2819. A spec passa de 8 e foi aberta a `-2`, como manda a prática. O CI as rodou verdes no head, nos jobs `mutação (specs do diff)`, e não rerrodei. O mutante de custo, antes equivalente declarado, agora tem o teste de contagem e morre.
- **Tamanho (H1):** `hooks/conformidade.py` tem +18/−3, com comentários e docstring. É um comportamento só, bem abaixo do teto.
- **Commits e changelog:** Conventional Commits em português, com o fragmento `changelog.d/v049-hook-formas-seguras.md` na seção Corrigido e o `[afrouxa-regra: R-CONFORMIDADE]`.
- **Catraca:** está vermelha só pelo `afrouxa-regra` do título, à espera do rótulo do dono depois das 3 revisões, e o `catraca (conferência)` está verde.
- **Observação ao autor, sem achado de código:** a descrição do PR 1606 ficou na 1.ª rodada. Ela fala em mutantes de um a sete com o de custo equivalente, em um teste só e em 15 linhas. Hoje são 9 mutantes em duas specs, com o teste de custo, 2 testes e +18/−3. Atualize o texto antes do `gh pr ready`, com os links dos 3 pareceres.
- **Fora do escopo:** o comando `e` do sed GNU, que o autor já apontou e que vale na base, fica com a segurança, como cartão.
