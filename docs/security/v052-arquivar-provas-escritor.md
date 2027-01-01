---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-escritor
commit: 1f7cb712822c8290e9ee82205c3e957e512c24a1
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, a ferramenta que move e traz de volta as provas antigas (E900.1643, PR 2078)

**Veredito atual (rodada 2):** aprovado. Os três achados da rodada 1 estão fechados; resta uma recomendação não explorável (A4).

Gatilhos: controles do Forge (`bin/forge-check` e `bin/forge_check_provas.py`, caminhos protegidos pela catraca).

- ci: 1f7cb712822c8290e9ee82205c3e957e512c24a1 verde

## Rodada 1 (3bac7062917f8d1f1f4e1d94c260d732c38e5b41, reprovado)
Reprovado por um bloqueante (A1). Nenhuma prova some nem é forjada nas sondas; o que muda é a ordem entre a prova movida e as linhas que ficam, e um leitor decide por essa ordem.

Afrouxamento na rodada 1: sim, e coberto pela decisão do dono de 29/12 18:00. A prova passa a poder sair do pedido, só pela ferramenta. A proteção das linhas de prova segue a mesma na parte arquivada.

### Achados da rodada 1 (fechados na rodada 2)
- A1 (bloqueante) bin/forge_check_provas.py:277 · reproduzido: a conferência não compara `bases_do_pedido`. A entrega movida passa para antes da `conferida` solta ou da base do dono que fica; o `Desde` muda, pode encolher o delta conferido, e o `--voltar` não o restaura. Recusar se a lista mudar.
- A2 (recomendado) bin/forge_check_provas.py:210 · reproduzido: a linha de decisão com segundos, fuso, `~` ou `h` no carimbo, que o hook protege, sai do pedido se também cita parecer conferido. Parar o corte em toda linha que o hook conta como decisão.
- A3 (recomendado) bin/forge_check_provas.py:230 · não explorável: o hook recusa o link a todo papel. O temporário da parte com outro nome físico é truncado, e o outro arquivo perde o conteúdo. Recusar o temporário com mais de um nome ou criá-lo sempre novo.

### Sondas da rodada 1
- S1 · selo, `E1 conferida <c2>` solta, `entrega conferida <c1>`; `--provas`, depois `--voltar` · espera: `desde_valido` em c1 nos três momentos · obtido: c1 antes, c2 movido, c2 depois do `--voltar`, os dois comandos com rc 0
- S2 · decisão do dono, selo, base do delta fixada pelo dono, `entrega conferida`; `--provas` · espera: `bases_do_pedido` na ordem dono, conferida · obtido: conferida, dono, com rc 0

### Detalhe da rodada 1
- **A1, severidade média, esforço P, dono: `tech-lead`.** A última linha de `bases_do_pedido` diz de que commit a conferência da entrega parte. Mover troca essa linha sem aviso. Na S1 ela vai para um commit mais novo, e os commits entre os dois saem da conferência. Não precisa de má-fé: basta o uso normal. Em cópias descartáveis dos 22 registros acima de 50 mil bytes, 6 mudam a última base; são antigos, de até 85 mil bytes, e nenhum dos grandes muda. Correção mínima: na `conferir_troca`, comparar também `bases_do_pedido` antes e depois e recusar se diferir, com teste nos dois sentidos e mutante. O `--voltar` passa pela mesma função e fica coberto.
- **A2, severidade baixa, esforço P, dono: `tech-lead`.** O corte usa `e_linha_de_decisao`; o hook soma a ela a forma que o registro do dono lê, mais larga. A linha continua protegida na parte, mas deixa o pedido. Nenhuma ocorrência nas 22 cópias. O review achou outra borda da mesma linha de código; a mesma correção fecha as duas.
- **A3, severidade baixa, esforço P, dono: `tech-lead`.** `ln`, `link` e `cp -l` para o temporário foram recusados nas duas sessões. É defesa em profundidade.

O review do `tech-lead`, publicado antes do parecer da rodada 1, traz o A1 também. A troca de ordem apareceu na minha sonda antes de eu o ler; o caso em que o delta encolhe veio dele, e eu o reproduzi à parte. Antes disso, eu daria a esse achado peso menor.

### O que foi conferido na rodada 1
- **Parte trocada:** relida do disco com sha256 antes de o pedido mudar; diferente, recusa nos dois sentidos (testes do diff).
- **Link e arquivo especial:** pasta, parte e temporário por link simbólico e temporário FIFO recusam, com o pedido igual.
- **Corrida:** leitura, troca e gravação sob a trava do `brief selar` e do `anotar`; a linha de outro escritor não se perde (teste do diff).
- **Forma ruim:** id com caminho, vazio ou com extensão, referência escrita à mão e quebra de linha disfarçada recusam, com o pedido igual.
- **Hook na parte com o texto que esta ferramenta grava:** tirar ou mudar selo, entrega ou parecer pela edição, e apagar ou regravar pelo terminal, recusam nas duas sessões. O PR não toca `hooks/`.
- **Cópias dos registros:** o conjunto das linhas ficou igual ao mover e ao voltar, e a contagem de decisões no pedido não mudou. Os originais ficaram intocados, conferidos por sha256.

CI da rodada 1: suíte, instalação, catraca e mutação do diff verdes. Rodaram aqui os dois arquivos de teste do diff (73 testes, verdes) e as sondas. Queda de energia não foi testada.

## Rodada 2 (delta 3bac7062917f8d1f1f4e1d94c260d732c38e5b41..1f7cb712822c8290e9ee82205c3e957e512c24a1, aprovado)
Delta lido: `bin/forge_check_provas.py`, o texto de ajuda em `bin/forge-check`, os testes e os mutantes.

- afrouxamento real: não neste delta. Ele só acrescenta recusas; o afrouxamento do PR segue o da rodada 1, coberto pela decisão do dono de 29/12 18:00.

## Achados
- A4 (recomendado) bin/forge_check_provas.py:209 · não explorável: o hook recusa a decisão escrita à mão. Com segundos no carimbo e quebra Unicode entre a frase do dono e o `:`, a linha que cita parecer conferido ainda sai do pedido. Testar o registro também na linha inteira, não só nos pedaços.

## Detalhe dos achados
- **A1 fechado.** `bin/forge_check_provas.py:280` compara `bases_do_pedido` antes e depois e recusa; a linha 254 faz a mesma conferência antes de gravar a parte. As S1 e S2 agora recusam com rc 2, com o pedido igual e sem parte solta. Testes: `test_bases_da_conferencia_mudariam_recusa` e `test_bases_trocadas_por_quem_montou_o_texto_recusa_nos_dois_sentidos`.
- **A2 fechado.** `bin/forge_check_provas.py:209` para o corte também na forma que o registro do dono lê. Das 210 combinações de marcador, carimbo e frase que também são prova, nenhuma que um leitor ou o hook conta como decisão sai do pedido. Teste: `test_decisao_em_forma_que_so_um_leitor_aceita_nao_sai`.
- **A3 fechado.** `bin/forge_check_provas.py:229` recusa o temporário com mais de um nome, e o outro arquivo fica como estava. Teste: `test_temporario_com_outro_nome_recusa`.
- **A4, severidade baixa, esforço P, dono: `tech-lead`.** O hook lê a linha até a quebra comum; o corte a parte também nas quebras Unicode e perde essa borda. A linha vai inteira para a parte, segue na leitura do pedido com as partes e o `--voltar` a devolve. Correção mínima: incluir a própria `linha` entre os pedaços testados.

## O que foi conferido na rodada 2
- **Família de mover e voltar:** 2.100 históricos gerados, com selo, entrega, parecer, `conferida` solta, recuada ou na mesma linha de outra prova, base do dono, decisão e quebras Unicode. De 1 a 5 operações seguidas em cada um: 938 movidas e 390 voltas feitas, o resto recusado. Em todas, a lista das bases, o conjunto das linhas e as decisões no pedido ficaram iguais; nenhuma recusa mudou o pedido.
- **Outros leitores que dependem da ordem:** selo vigente, etapa conferida, brief pronto e correção de parecer usam só a ordem entre as provas, que a conferência já exigia igual.
- **Cópias dos 22 registros acima de 50 mil bytes:** nenhuma base, linha ou decisão mudou ao mover ou voltar. Os 6 que trocavam a base agora recusam e dizem até onde mover. Os originais ficaram com o mesmo sha256.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação das quatro listas do diff estão verdes; pendem só os pareceres e o rótulo. Aqui rodaram `tests/test_arquivar_historico.py` e `tests/test_provas_arquivadas.py` (79 testes, verdes) e as sondas, em pasta descartável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. Não rodei varredura de segredo nem de análise estática. Queda de energia não foi testada.
