---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fila-f5-tamanho-volta
commit: a5c51eb864dfbd6f2cd5854a9972f7e04f23b790
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v048 (E14.1537), F5-TAMANHO-PELA-FERRAMENTA no brief gerar --volta, PR 1158

1.ª rodada (`R-REVIEW`) no head 7c0188c5, feita por uma instância diferente da autora. O PR está empilhado sobre o #1156 (VOLTAS-REVISOR-WT-RUIDO, aberto, com review próprio); o diff do item é o commit 7c0188c5 e só ele foi revisado aqui. O #1156 entra antes na develop.

- ci: 7c0188c534b631af80f743d3e66c7b56a39ccc67 verde
- CI: os runs 47202442591 (CI) e 47202442545 (Catraca) do head estão concluídos com sucesso (suíte 10/10, python 3.14, instalação, catraca de conferência); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
- testes do item: `python3 -m unittest tests.test_f5_tamanho_na_volta` na cópia do head: 3 testes, OK (1,3 s).
- mutantes declarados: `bin/forge-mutante tests/mutantes/v048-fila-f5-tamanho-volta.json` (rev 7c0188c534b6): F5V-M1 a F5V-M4 morreram; o F5V-M1 morre por erro do teste, não por asserção (A2).
- guardas do diff: `bin/forge-check:1595` (`if numstat is None`), `:1598` (`if not aviso`), `:1602` (`if corte else`) e o laço de `:5402`, um mutante por linha.
- tamanho (H1): 17 linhas de código em `bin/forge-check` e 1 em `bin/forge-testes` no commit do item, um comportamento.
- reúso: a medida usa `contagens_do_intervalo`, `linhas_de_codigo`, `aviso_de_linhas` e `corte_do_intervalo`, que já existem, sem duplicar o cálculo do H1; o teste limpa o ambiente (`ambiente_limpo`, AR-4) e está no mapa `FORGE_CHECK` de `bin/forge-testes`.
- segurança e QA revisam em paralelo; valem os pareceres deles, não refeitos aqui.

## Revalidação (E14.1555, head a5c51eb8)
Instância diferente da autora; lido só o delta (`forge-check parecer delta`, intervalo 7c0188c5..a5c51eb8, `revalida: sim` por `bin/forge-testes`). O head é o merge de `origin/develop` (629e298e, PR 1156) sobre 2bd1686b.

- delta lido: a tupla `FORGE_CHECK` de `bin/forge-testes:166`; a resolução do conflito (`git show --cc a5c51eb8`) é a união das duas listas: `test_forge_check_volta` (da develop) e `test_f5_tamanho_na_volta` (do item), sem perder nem duplicar nome (139 nomes, 0 repetidos, todos com `tests/<nome>.py`). Contra a develop, o diff de `bin/forge-testes` é só a entrada do item.
- `bin/forge-testes --listar bin/forge-check` aponta os dois módulos.
- o patch de `bin/forge-check` contra a develop é o mesmo do commit do item 7c0188c5 (linhas +/- iguais); o resto do delta impresso veio da base (PR 1156, revisado lá).
- ci: a5c51eb864dfbd6f2cd5854a9972f7e04f23b790 verde
- CI: runs 47254788141 (suíte 10/10, python 3.14, instalação, passos, verificações longas) e 47254902241 (catraca de conferência) concluídos com sucesso no head; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- teste do item: `python3 -m unittest tests.test_f5_tamanho_na_volta` na cópia do head, 3 testes, OK. Mutante não rodado de novo: o delta não muda linha de guarda.
- A1 a A3 seguem recomendados, sem mudança.

## Achados
- A1 (recomendado) bin/forge-check:5402 · O cartão diz que a volta "devolve com o corte"; o aviso sai só no stderr de quem gera e o brief da volta não leva a medida nem o corte, então o autor não o vê. Pôr o aviso no `## Entregar (volta n)` do brief.
- A2 (recomendado) tests/test_f5_tamanho_na_volta.py:58 · O F5V-M1 morre por erro (`None` em `linhas_de_codigo`), não por asserção, e o teste chama a função direto, sem provar que o gerador segue vivo; testar o `brief gerar --volta` com o Base-sha ilegível.
- A3 (recomendado) bin/forge-check:5402 · A medida usa o Base-sha do brief anterior; com a develop tendo mesclado a pilha de baixo (aqui o #1153 depois do 8adc3059), o diff `Base-sha...ref` conta linhas já integradas. O cartão pede contra a develop: medir a partir do merge-base com a base atual.

## Sondas

## Parecer
Aprovado na revalidação do head a5c51eb8: a resolução do conflito preserva os dois nomes da tupla e não muda comportamento. Da 1.ª rodada: O item faz o que o cartão pede no essencial (medir o tamanho a cada volta e avisar com o corte), reaproveita as funções do H1 sem duplicar regra e não afrouxa nada: a recusa continua na abertura e na catraca. Os três achados são recomendados e vão para as ideias depois do merge.
