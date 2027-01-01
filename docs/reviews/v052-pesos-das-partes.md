---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pesos-das-partes
commit: 318cffbf3108dab4348dda5f119a1cec67420c57
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 (E900.1483), a divisão das partes da suíte com pesos novos (PR 2052)

Duas rodadas neste arquivo. A que vale é a segunda, a partir de "Revalidação"; a primeira fica como registro.

## Primeira rodada, head 7cf8166b3516241cc4ef1ac4ffa8a20f2ae1b7dc (reprovado)

### Achados da primeira rodada
- A1 (bloqueante) tests/pesos-d4.json:1 · com estes pesos a parte 10/10 vai de 120 a 134 unidades e a anotação de tempos passa de 4096 caracteres; a API a devolve cortada e o `pesos-do-ci.py` descarta a rodada inteira. Conserto: `LIMITE_DA_ANOTACAO` em 3900 (scripts/suite-partes.py:60), com teste.
- A2 (recomendado) docs/engineering/testes-mais-lentos.md:48 · o texto deixa o ganho para "a rodada do CI", que já existe: na 53009707997 o job mais lento levou 484 s, contra 682 s na 52984781999. Grave o número e, no corpo do PR, troque 152 por 151 unidades sem peso.

### Sondas da primeira rodada
- S1 · `coletar` do pesos-do-ci.py com as anotações baixadas da rodada 53009707997 (head deste PR) · espera: 1 conjunto completo de pernas · obtido: 0 conjuntos e 0 amostras; a mensagem da parte 10/10 tem 4096 caracteres e não é JSON válido
- S2 · a mesma chamada com a rodada 52997920104 (pesos antigos), como controle · espera: 1 conjunto completo · obtido: 1 conjunto e 672 amostras
- S3 · `anotacoes_de_tempos` sobre a árvore de hoje, 10 partes · espera: toda mensagem até 4096 caracteres · obtido: maior de 3872 com os pesos da base e de 4450 com os do head
- S4 · a mesma chamada com `LIMITE_DA_ANOTACAO` em 3900 e os pesos do head · espera: toda mensagem até 4096, sem perder unidade · obtido: maior de 3739 em 10 partes e de 3749 em 5, todas as unidades presentes, até 2 blocos por parte

### O que a primeira rodada concluiu
Reprovado só pelo A1. O CI daquele head estava verde.

O comentário de `LIMITE_DA_ANOTACAO` supunha 64 KB por mensagem, mas a leitura pela API devolve 4096 caracteres. O limite já estava errado antes; a base cabia por pouco (3872), e os pesos novos passaram dele. Cada rodada nova perderia a parte 10/10, e o coletor só aceita o conjunto completo.

Pesos e divisão por chave, conferidos por descoberta, sem rodar teste, com os pesos da base e do head sobre a mesma árvore:
- 14719 testes, nenhum repetido e nenhum fora da divisão, em 10 e em 5 partes, antes e depois.
- De 521 para 695 chaves: nenhuma saiu, nenhuma é fantasma e nenhuma unidade do plano ficou sem peso.
- `test_fechar_automatico`: 13 unidades, 77 de 77 testes, a única classe coberta. `test_forge`: 16 unidades, 747 de 747, 90 de 90 classes. `test_hooks`: 44 unidades, 287 de 287, 19 de 19 classes. O que não tem chave própria fica na unidade do módulo.
- Maior peso: `test_catraca`, 223,7 s, abaixo do limite de 225 s.

Números do corpo e do doc: a simulação foi refeita com as anotações das três rodadas, e os 12 valores da tabela batem. As duas rodadas do Diário (52996281834 e 52999739540) têm uma parte cada parada pelo prazo de 1020 s, sem teste reprovado, como o corpo diz.

## Revalidação, head 318cffbf3108dab4348dda5f119a1cec67420c57

Lido: o delta `7cf8166b3516241cc4ef1ac4ffa8a20f2ae1b7dc..318cffbf3108dab4348dda5f119a1cec67420c57`, 1 commit e 5 arquivos, e quem usa `LIMITE_DA_ANOTACAO`.

## Sondas
- S5 · `anotacoes_de_tempos` no head, com os pesos do head, em 10 e em 5 partes · espera: toda mensagem até 4096, sem perder unidade · obtido: maior de 3739 em 10 partes e de 3749 em 5, todas as unidades presentes, até 2 blocos por parte
- S6 · as anotações da rodada 53013801531 (este head) baixadas da API · espera: todas JSON válido · obtido: 11 mensagens válidas, a maior de 3706 caracteres; a parte 7/10 saiu em 2 blocos, com 134 unidades
- S7 · `coletar` com essa rodada, somado às unidades conhecidas o módulo que só a `develop` tem · espera: 1 conjunto completo · obtido: 1 conjunto e 696 amostras; a rodada anterior segue com 0

## Parecer
**Aprovado.** Os dois achados estão fechados e o conserto não trouxe defeito novo.

afrouxamento real: não. O conserto só reduz o tamanho de cada anotação do CI. Nenhum teste some, é pulado ou perde exigência; prazo, número de partes, limite de 225 s e teto de pulados são os mesmos.

- ci: 318cffbf3108dab4348dda5f119a1cec67420c57 verde

### Os achados da primeira rodada
| Achado | Situação |
|---|---|
| A1 | fechado: limite de 3900, com o comentário do corte na leitura, teste e mutante; a rodada deste head volta a ser lida inteira pelo coletor (S6 e S7) |
| A2 | fechado: o doc traz 484 s contra 682 s, com as duas rodadas e a ressalva de ser uma medida só; o corpo diz 151 |

### O teste mudado ficou mais estrito
A catraca avisa "valor esperado trocado" em `tests/test_suite_partes.py:739`. A troca aperta:
- Antes, a linha inteira podia ter o limite mais 400: 12400 com o limite antigo e 4300 com o novo. Agora a mensagem tem de caber em 4096.
- O teto antigo acompanhava a constante, então subir o limite nunca o derrubava. O novo é fixo: voltar a 12000 o derruba, e é isso que o mutante declarado prova no CI.
- As outras exigências do teste seguem: numeração dos blocos, todas as unidades presentes e nenhuma anotação acima do máximo de blocos.

### O que mais o limite alcança
- **Anotação de falha:** o texto agora para em 3900 caracteres, e não em 12000. Pela API ele já chegava cortado em 4096. O resto continua no log.
- **Máximo de blocos:** são 8 por passo, e a maior parte de hoje usa 2, também na divisão em 5 do Diário. Há folga.

### Pesos e divisão
`tests/pesos-d4.json` é o mesmo da primeira rodada, byte a byte. Vale o que ela conferiu: nenhum teste some, repete ou muda, e a divisão de `test_fechar_automatico`, `test_forge` e `test_hooks` cobre todas as classes deles.

### O ganho desta rodada
Tempo do job mais lento, em segundos:

| Rodada | Mais lento | Mais rápido |
|---|---|---|
| 52984781999 (PR 2046) | 682 | 296 |
| 53009707997 (este PR, head anterior) | 484 | 309 |
| 53013801531 (este PR, este head) | 458 | 276 |

Contra os 682 s, são 224 s a menos (33%). São duas rodadas seguidas abaixo de 500 s, e o critério de reversão não foi atingido. A máquina varia entre rodadas, e o ganho no Diário segue sem medida.

### Testes e CI
- CI do head concluído e verde: as 10 partes, a instalação, a catraca e a spec de mutação do item. Falta só o que espera este parecer.
- Aqui rodei `tests.test_suite_partes` (82 testes, OK) e as sondas.
- Sobre a S7: a rodada do CI testa a junção com a `develop`, que já tem um módulo de teste que esta branch não tem (`test_mescla_le_protecoes`). Lido da árvore da branch, o coletor recusa a parte dele; na `develop`, onde ele roda, o módulo existe. Não é defeito deste PR.
