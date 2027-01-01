---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-escritor
commit: 1f7cb712822c8290e9ee82205c3e957e512c24a1
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, a ferramenta que move e traz de volta as provas antigas (E900.1641, PR 2078)

A 1.ª rodada vem primeiro, com o texto de então; a revalidação, que vale para o head atual, está abaixo dela.

## Achados da 1.ª rodada (fechados), no head `3bac7062917f8d1f1f4e1d94c260d732c38e5b41`
- A1 (bloqueante) bin/forge_check_provas.py:277 · reproduzido: a conferência não compara `bases_do_pedido`. Com `conferida <sha>` solta ou base fixada pelo dono entre as provas, mover troca o `Desde` da entrega, diz "feito", e o `--voltar` não o restaura. Recusar quando essa lista mudar, com teste e mutante.
- A2 (recomendado) bin/forge_check_provas.py:210 · reproduzido: prova e decisão do dono na mesma linha do arquivo, separadas por U+2028, saem juntas, porque o corte lê por `\n` e os leitores por `splitlines()`. Nenhuma ocorrência no ensaio. Parar o corte em toda linha que o hook conta como decisão.

## Sondas da 1.ª rodada
- S1 · selo, `E1 conferida <c1>`, `entrega conferida <c2>`; `--provas`, depois `--voltar` · espera: `desde_valido` em c2 nos três momentos · obtido: c2 antes, c1 movido, c1 depois do `--voltar`, os dois comandos com rc 0
- S2 · selo, `base do delta fixada pelo dono <c1>`, `entrega conferida <c2>`; `--provas`, depois `--voltar` · espera: c2, origem conferida, nos três momentos · obtido: c1, origem dono, movido e depois do `--voltar`, rc 0
- S3 · selo, `E1 conferida <c2>`, `entrega conferida <c1>`; `--provas` · espera: `Desde` em c1, como antes · obtido: c2, mais novo: o delta a conferir encolhe sem aviso, rc 0

## Parecer da 1.ª rodada
**Reprovado**, por um bloqueante (A1). O resto do que o brief pede está cumprido, e o conserto é pequeno. O CI daquele head estava verde.

### Por que o A1 bloqueia
- O `Desde` da entrega é a última linha de `bases_do_pedido`, na ordem do arquivo. Essa lista junta a `entrega conferida`, que a ferramenta move, com a `conferida` solta e a base fixada pelo dono, que ela deixa no lugar. Ao subir para a posição da primeira prova, a entrega passa para antes das outras.
- A conferência compara só os três tipos movidos e o conjunto das linhas. Os dois ficam iguais, e o resultado do leitor muda.
- O critério de reversão do PR é "se um leitor der resultado diferente, rodar `--voltar`". Nesse caso ele não desfaz: as provas voltam juntas, na posição da referência.
- **Alcance medido:** ensaio só em cópias, com todos os registros. De 221 em que houve prova a mover, 9 mudam a lista de bases e também a última base. São registros antigos, de até 85 mil bytes. Os grandes, que são o motivo do item, não mudam.
- **Conserto sugerido:** na `conferir_troca`, recusar também quando `bases_do_pedido` der lista diferente antes e depois. Pelo ensaio, a recusa não alcança nenhum registro grande. O item já está em 150 linhas: compense a linha nova ou declare o teto.

### Afrouxamento na 1.ª rodada: sim, e coberto
A prova passa a poder sair do pedido, só pela ferramenta. A decisão do dono de 29/12 18:00 cobre: "pode mover as provas antigas para o histórico"; o resumo do time acrescenta a mesma proteção e nada apagado. A guarda da parte e da referência, do corte anterior, já está na base, e este PR não toca `hooks/`. O A1 é o ponto em que o resultado ainda não é o mesmo.

### O que o brief perguntou
| Pergunta | Resposta |
|---|---|
| Sequência das provas e conjunto das linhas iguais, ao mover e ao voltar | sim para os três tipos, nas 221 cópias; não para as bases do delta (A1) |
| Decisão do dono não sai do pedido | sim em todas as cópias, pela contagem do próprio hook; exceção só no caso montado do A2 |
| A parte vai ao disco e é relida antes de o pedido mudar | sim: `fsync` da parte, troca de nome, `fsync` das duas pastas, releitura com sha256 e só então o pedido |
| Queda em qualquer passo | processo encerrado antes e depois de cada um dos 6 passos: 12 casos, nenhuma linha perdida ou repetida; repetir termina o trabalho ou diz que não há mais o que mover |
| Mesma trava do `brief selar` e do `anotar` | sim, `pedido_travado` nos três |
| Algum registro de verdade movido | não: nenhum no diff, e o ensaio usou cópias já apagadas |

### Outros leitores
No ensaio, selos, entregas, pareceres, decisões, patches do dono e estado das etapas saem iguais depois de mover e depois de voltar. A contagem de erros lê também a parte que fica no disco depois do `--voltar`, mas junta as linhas de mesma chave e não conta duas vezes (por leitura).

### Testes da 1.ª rodada
- `tests.test_arquivar_historico` e `tests.test_provas_arquivadas`: 73 testes, verdes aqui.
- A suíte e as três specs de mutação são as do CI, verdes no commit revisado; não as rodei.

### Limite da 1.ª rodada
Queda de energia não foi testada: as sondas encerram o processo, não a máquina.

## Revalidação no head `1f7cb712822c8290e9ee82205c3e957e512c24a1`
Delta lido: de `3bac7062917f8d1f1f4e1d94c260d732c38e5b41` a `1f7cb712822c8290e9ee82205c3e957e512c24a1`, 2 commits e 6 arquivos: `bin/forge-check`, `bin/forge_check_provas.py`, o fragmento do changelog, duas specs de mutação e `tests/test_arquivar_historico.py`.

- **A1 fechado.** A `conferir_troca` recusa quando `bases_do_pedido` muda, ao mover e ao voltar. Os três casos da 1.ª rodada agora são recusados, com o pedido intacto e sem parte no disco (S4 a S6). A saída que a mensagem ensina, mover primeiro até a linha que fica, funciona (S7).
- **A2 fechado.** O corte para em toda linha que o `forge-check` ou o `forge_dono` lê como decisão, também depois de U+2028 (S8), e com segundos, fuso, `~` ou `h` no carimbo (teste novo).
- **Critério do desenho, corte 3, cumprido.** Mover e voltar dão a mesma sequência de provas, o mesmo conjunto de linhas e as mesmas bases. A posição de cada linha não é prometida, e a ajuda do `--voltar`, o fragmento e o corpo do PR dizem isso.
- **Defeito novo:** nenhum encontrado. A conferência feita antes de gravar usa a ordem em que as provas ficariam; a final segue sobre o texto que vai ao pedido, com a parte relida do disco. A recusa do temporário com mais de um nome só acrescenta proteção, e a sobra de uma queda continua aceita.

### Ensaio, só em cópias descartáveis
Os 627 registros, com `--ate` 28/12 00:00, comparando provas, bases, conjunto das linhas e a contagem de decisões do próprio hook:

| Resultado | Registros |
|---|---|
| movem e voltam, tudo igual nos dois momentos | 210 |
| sem prova a mover | 408 |
| recusados porque as bases mudariam, sem nada movido | 9 |
| com alguma diferença | 0 |

Os 9 recusados têm até 84.699 bytes. Os 6 acima de 500 mil bytes, que são o motivo do item, movem. Nenhum registro de verdade foi movido.

## Sondas
- S4 · selo, `E1 conferida <c1>`, `entrega conferida <c2>`; `--provas` · espera: recusa, pedido intacto, sem parte no disco · obtido: rc 2, pedido intacto, nenhuma parte
- S5 · selo, `base do delta fixada pelo dono <c1>`, `entrega conferida <c2>`; `--provas` · espera: recusa, pedido intacto, sem parte no disco · obtido: rc 2, pedido intacto, nenhuma parte
- S6 · selo, `E1 conferida <c2>`, `entrega conferida <c1>`; `--provas` · espera: recusa, pedido intacto, sem parte no disco · obtido: rc 2, pedido intacto, nenhuma parte
- S7 · o caso da S4 em dois passos, primeiro até antes da `E1 conferida`, depois o resto, e `--voltar` · espera: bases iguais em cada momento · obtido: rc 0 nos três comandos, bases e conjunto das linhas iguais
- S8 · entrega e decisão do dono na mesma linha, separadas por U+2028; `--provas`, depois `--voltar` · espera: a linha fica no pedido · obtido: só o selo anterior saiu; bases e conjunto das linhas iguais ao voltar

## Parecer
**Aprovado.** Os dois achados estão fechados e o conserto não trouxe defeito novo.

- ci: 1f7cb712822c8290e9ee82205c3e957e512c24a1 verde

- **Testes tocados:** `tests.test_arquivar_historico` e `tests.test_provas_arquivadas`: 79 testes, verdes aqui.
- **Suíte e mutação:** as do CI, verdes no head, com as quatro specs do item; não as rodei.
- **Tamanho:** 144 linhas a mais e 6 a menos em `bin/`, dentro do teto de 150.

afrouxamento real: sim, e coberto. É o mesmo da 1.ª rodada: a prova pode sair do pedido, só pela ferramenta, pela decisão do dono de 29/12 18:00. O delta não enfraquece nenhum controle: só acrescenta recusas, e não toca `hooks/`.

### Limite desta revalidação
Queda de energia segue sem teste, e o uso num registro de verdade também: só cópias foram movidas.
