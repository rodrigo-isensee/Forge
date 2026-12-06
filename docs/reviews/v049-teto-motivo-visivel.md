---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teto-motivo-visivel
commit: 80270cb0048bf8b08a41c21a918f7d2ce21d4e09
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.727), PR 1281, motivo do teto em comentário HTML

Escopo: diff `e098df6c..80270cb0`, da merge-base com a develop até o Revisar-sha. O Base-sha do brief, `3f1c3735`, é ancestral de `e098df6c`; o que fica entre os dois é o PR 1279, que já está na develop. São 4 commits (`2fc9b25c`, `461325e1`, `c0c83d11` e `80270cb0`) em 7 arquivos: `bin/forge_tamanho.py`, `tests/catraca.py`, os testes, 3 specs de mutante e o changelog.

## Verificações
- ci: 80270cb0048bf8b08a41c21a918f7d2ce21d4e09 verde
  - `gh pr checks 1281`: run 47606373800 (headSha 80270cb0, `completed success`) e run 47606373792 (catraca, headSha 80270cb0). As suítes 1/10 a 10/10, a instalação, as verificações longas, o teto de pulados, a árvore já provada e a catraca (conferência) estão em `pass`. Só `bateria (espera parecer)` e `catraca (espera rótulo)` estão pendentes: uma espera os pareceres e a outra o rótulo do dono (ADR 0008).
- Os testes de `2fc9b25c` falham na base, conferido num clone em `2fc9b25c` com o código de `e098df6c`: `python3 -m unittest tests.test_forge_tamanho tests.test_catraca.TamanhoNoTextoDoPr` dá `FAILED (failures=6)`. Falham os 4 subcasos do comentário em `test_motivo_escondido_em_comentario_html_nao_conta`, o assert de `falta_de_motivo` e `test_motivo_em_comentario_html_barra_e_o_visivel_imprime_a_linha_lida`. No head, os mesmos módulos dão OK.
- Mutantes: `bin/forge-mutante` recusou rodar porque a máquina estava acima do teto (load1/nproc 1.00, teto 0.75), sem executar nada. Rodei os mesmos trechos `de`→`para` à mão, um por vez, cada um só com os testes da spec, no clone em `80270cb0`. TMV-M1, TMV-M2, TMV-M3 e TMV-M4 morreram. Das specs realinhadas, também morreram M6 (`v048-f5-tamanho-resto.json`, agora em `bin/forge_tamanho.py`) e M17 (`v0474-h1-ferramenta.json`). O `de` de cada um aparece uma vez só no arquivo.
- `bin/forge-mutante --cobertura --base e098df6c`, rc=0: `coberta · bin/forge_tamanho.py:81 · TMV-M4` e `isenta · tests/catraca.py:2254(base)`. `bin/forge-mutante --conferir --base e098df6c`: "conferidas: o trecho de cada spec do diff está no lugar".
- Tamanho (H1): cerca de 13 linhas de código somadas, 12 em `bin/forge_tamanho.py` (docstrings incluídas) e 1 em `tests/catraca.py`, bem abaixo do teto. É um comportamento só: o motivo só vale se estiver visível.

## Leitura
- Desenho: `linha_de_motivo` vira a fonte única da linha do motivo. `tem_motivo`, `falta_de_motivo`, `recusa_de_abertura` (o caminho de `tamanho_na_abertura`) e `forge_pronto` passam por ela, e a catraca imprime a linha que ela devolve. Antes, a catraca relia o corpo cru com o seu próprio `next`. Agora não há mais duas leituras que podem divergir: a catraca só chega ao `print` depois que `tamanho_na_abertura` aceitou o mesmo `corpo` com o mesmo `total`, então o valor nunca é `None` ali.
- Regex: `<!--.*?(?:-->|\Z)` com `re.S` tira o comentário fechado e também o sem fechamento até o fim do corpo. O erro possível é só recusar a mais, nunca liberar a mais. A âncora `^` com `re.M` roda sobre o texto já limpo, então `<!-- nota -->teto: ...` passa como o leitor vê. Já `teto: excedido, 180 linhas, <!-- x -->` fica sem `\S` depois da vírgula e é recusado.
- A isenção é legítima. A condição `int(m.group(1)) >= total` saiu de `tests/catraca.py` e foi para `linha_de_motivo`. Lá, o TMV-M3 a muta e o M6 realinhado também, e os dois morrem. A linha que sobrou na catraca é só um `print`, sem guarda. Não há buraco de cobertura: a `--cobertura` aponta a linha da base como isenta e a nova como coberta.
- Specs antigas (AR-12): o autor já atualizou M17 e M6 no mesmo PR que muda a linha. Por isso não há recorrência a registrar em `docs/engineering/achados-recorrentes.md`.
- Os testes verificam comportamento, sem ler a fonte. Os casos negativos são o bloco comentado, o motivo só comentado, o comentário colado e o comentário sem fechamento. Os positivos são o comentário antes da linha e o comentário depois do motivo, o que protege contra apertar demais. Na catraca, o teste cobre os dois ramos: recusa e linha impressa como o leitor a vê.
- Conferi os itens do Entregar contra os commits: E1.715 tem teste vermelho (`2fc9b25c`), correção (`461325e1`), isenção (`c0c83d11`) e specs alinhadas (`80270cb0`). Não falta nada.

## Achados
- A1 (recomendado) bin/forge_tamanho.py:16 · `<!--` em código inline é texto visível no GitHub, mas a regex o lê como comentário sem fechamento e apaga o resto do corpo, então o teto visível depois dele é recusado (sonda: tem_motivo com esse código inline antes da linha, 180, dá False). Só recusa a mais.

## Parecer
Aprovado. A entrega faz o que a E1.715 pede: a linha `teto: excedido` escondida em comentário HTML não libera mais o teto do H1, e a leitura do motivo passa a ter uma fonte única, usada pela catraca. Os testes falham na base e passam no head, os 4 mutantes novos e os 2 realinhados morrem, a isenção é legítima e o CI do head está verde. O A1 só recusa a mais, então vira cartão depois do merge.
