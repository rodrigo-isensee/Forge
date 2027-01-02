---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-processo-morto
commit: 47881b82ba491ff5d493cc5af40b41bef9747950
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2109 (E900.1854 e E900.1879, pareceres da E900.1866 e da E900.1880)

## Achados
- A1 (recomendado) tests/test_copia_parada.py:383 · mesma classe, fora do diff: `time.sleep` trocado vale no processo inteiro e a volta do vigia passa por ele; se cair nessa janela curta, `dormiu.assert_not_called()` reprova à toa. Sugestão: prender também o `sleep` no `vigiar_pai`.

## Rodada 2: o delta (E900.1880, outra instância)
Aprovado. Delta lido: `e31be82c2f9f1f1d84abfd046f10ec46364830b6..47881b82ba491ff5d493cc5af40b41bef9747950`, um commit, só `tests/test_suite_paralela.py` (+30 -14). O script e os 2 mutantes declarados são os mesmos da rodada 1: o diff deles entre os dois commits é vazio.

afrouxamento real: não. O teste ficou mais exigente: antes acompanhava um filho pelo `/proc`, e a ausência do arquivo contava como morte; agora exige os três filhos vivos antes e mortos depois. Nenhum teste, mutante nem prazo do vigia saiu ou cedeu.

Bloqueantes da rodada 1 deste papel: nenhum. O A1 segue recomendado, fora do diff, e fica para as ideias.

### O que foi conferido
- **Não passa sem ver os filhos.** Cada filho prende a trava e só então grava a marca; o teste exige as três marcas e a trava presa antes de matar o orquestrador. Sonda com filhos que não prendem a trava: reprovou em `a trava tinha de estar presa com os filhos vivos`.
- **Cai com o vigia desligado.** Lido no registro do CI do head: `M2 · morreu` (`if False:` no lugar da condição, contra este teste) e `M1 · morreu`. Nenhuma mutação rodou aqui. O filho solto vive até 60 s e o teste dá 15 s, então o fim natural dele não se confunde com o do vigia.
- **Não deixa processo nem pasta.** Depois das rodadas verdes, nenhum processo com o caminho do teste e a pasta temporária vazia. Na sonda que reprova, os filhos ainda apareciam logo no fim e tinham saído 2 s depois, também sem pasta.
- **Estável no sandbox.** 8 rodadas do teste, 4 delas ao mesmo tempo: 8 verdes, de 1,6 s a 2,1 s. Com as 2 da sonda, são as 10 execuções do teto.

### Não verificado
O teste com a máquina muito carregada, além das 4 rodadas simultâneas. Os prazos (30 s para o início, 15 s para um vigia de 1 s) dão folga.

- ci: 47881b82ba491ff5d493cc5af40b41bef9747950 verde

## Rodada 1 (E900.1866, commit `e31be82c2f9f1f1d84abfd046f10ec46364830b6`)
Aprovado. A causa está confirmada no código e nos logs das duas quedas, e o conserto fecha todos os casos de `os.getppid` trocado. O A1 é anterior a este PR, não mata processo e não segura a entrega.

Sem afrouxamento real: o vigia mantém o intervalo, a condição e o sinal; só muda de onde lê o pid do pai. Nenhum teste nem mutante saiu, e o encerramento do processo órfão, que não tinha teste próprio, passou a ter.

### As perguntas do brief
**1. A causa confere?** Sim. `processo` sobe o `vigiar_pai` numa thread antes dos testes, e a troca por mock em `os` vale para todas as threads. Nos logs da primeira tentativa das duas rodadas, o processo morto pelo sinal 9 parou no mesmo teste:
- rodada 53257101424, processo 3: 112 pontos impressos, e o 113.º teste da ordem é `test_atualizar.DeteccaoDoClaude.test_dentro`;
- rodada 52844978434, processo 2: 104 pontos impressos, e o 105.º teste é o mesmo.

A posição foi contada com os módulos do head, na ordem das unidades de cada log.

**2. A função presa na importação fecha todos os casos?** Para `os.getppid`, sim. O valor padrão é avaliado quando o script do processo filho carrega, antes de qualquer teste, e o pid do pai também é lido antes deles. Isso cobre `test_atualizar`, `test_doutor_objetos_vazios` e qualquer teste futuro que troque a função. Das outras duas funções que o vigia chama, `os.killpg` só é usada com o pai já morto, e `time.sleep` deixa o resíduo do A1.

**3. O vigia ainda encerra o grupo quando o processo principal morre?** Sim. O teste novo mata o orquestrador com o sinal 9 e exige o fim do filho. A sonda, com um pid de pai diferente do gravado, chega ao `killpg`.

**4. O teste ajustado em `tests/test_suite_partes.py` prova o mesmo?** Sim. A troca antiga deixaria de desligar o vigia, que poderia soltar a trava no lugar do código testado. A nova vale só no processo filho, onde o `killpg` é usado apenas pelo vigia; quem encerra o grupo no estouro do prazo é o `suite-partes`, em outro processo, com a função real. As asserções não mudaram.

**5. O teste novo depende do relógio?** Não a ponto de reprovar em máquina lenta. No da troca, a lentidão só poderia deixar de flagrar o defeito, nunca reprovar o código certo. No do órfão, a espera é por estado, com teto de 30 s para o início e de 15 s para um vigia que acorda a cada 1 s.

### Provas
- Os três testes do diff na cópia de revisão: `Ran 3 tests in 14.606s`, `OK`.
- Sonda sobre o `vigiar_pai` do head: com `os.getppid` trocado e o pai vivo, não chama o `killpg`; com o pai diferente, chama; com `time.sleep` trocado, as chamadas do vigia entram na conta do mock (A1).
- `forge-mutante --cobertura`: a condição mudada está coberta por M1 e M2; `--conferir`: trechos no lugar. A mutação rodou no CI, verde; aqui, nenhuma.
- Regras de ferramenta: citadas pelo CI do commit revisado, sem refazer. Os pulados são os jobs só do push na develop e a cobertura informativa.

### Não verificado na rodada 1
A frequência da queda antes e depois (as rodadas de 1500 repetições do autor) não foi refeita; o critério de reversão do PR cobre a volta do defeito.

O CI do commit da rodada 1 estava verde naquele parecer.
