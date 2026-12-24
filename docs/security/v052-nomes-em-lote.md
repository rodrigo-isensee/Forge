---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-nomes-em-lote
commit: 1a3ce35ed42363fb75b4d852bd18fab623755a3f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, nomes dos pareceres conferidos em lote (E900.50, PR 1740)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`)

## Achados

## Sondas

## Parecer
Aprovado, sem achado.

afrouxamento real: não. Nenhuma guarda sai nem muda. O lote só enche o cache que a leitura um a um já usava, com a mesma lista de arquivos, e a decisão sobre o parecer (blob igual ao do commit conferido, commit na história do head) segue no código de antes, que o PR não toca.

**Saída cortada, torta ou trocada faz um parecer contar com nomes errados?** Não achei caso.
- Corte: cortei a resposta do `rev-list` e a do `diff-tree` em cada posição, com o código de saída zero. Nos 491 cortes do `rev-list`, o commit que ficou inteiro entrou com os nomes certos e o resto foi para a leitura um a um. Nos 1.274 do `diff-tree`, nada entrou.
- Bloco de outro commit, repetido, fora de ordem, com sobra ou sem a marca do fim: o lote inteiro é descartado (`bin/forge-check:3079` e `bin/forge-check:3082`). Teste: `test_resposta_torta_do_diff_tree_nao_entra`.
- Nome de arquivo que imita um sha ou uma linha do git: lido certo, porque a separação é por NUL.
- Limite: o lote confere a forma da resposta, não o conteúdo. Uma resposta bem formada, com código zero e nome alterado seria aceita, como já era na leitura um a um; nos dois casos a base é o git da máquina.

**A falha do lote cai na leitura de hoje, sem aprovar nada?** Sim. Código diferente de zero e tempo esgotado saem antes de gravar no cache (`bin/forge-check:3068`, `bin/forge-check:3074` e `bin/forge-check:3082`), e a gravação é uma só, no fim. O commit que o git não lê continua como erro. Teste: `test_lote_que_falha_ou_estoura_o_tempo_nao_entra_e_a_leitura_segue_um_a_um`.

**Config da cópia ou estado do repositório escondem arquivo do commit?** Não. Comparei o lote com a leitura um a um em repositório de brinquedo, com 28 valores de config e mais `.gitmodules`, `refs/replace`, enxerto, grafo de commits e commit com pai inválido. Em nenhum caso o lote trouxe arquivo a menos. As diferenças vêm de duas chaves, já descritas no review: `diff.orderFile` muda a ordem, que não pesa no mapa de arquivo para commit, e, se o arquivo de ordem não existe, só o lote lê; com `diff.ignoreSubmodules=all`, o lote mostra o submódulo que a leitura um a um omitia. Nas duas, o lote dá os nomes da config padrão.

**Testes rodados aqui:** `tests.test_forge_check_git_em_lote`, 19 testes, OK. Suíte e mutação lidas do CI.

- ci: 1a3ce35ed42363fb75b4d852bd18fab623755a3f verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do diff e comparação local; sem ferramenta faltando.
