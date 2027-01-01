---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-causas-restantes
commit: 767a39785be43cf745c61c6a9583ae9b0c6ad354
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, causas restantes do recibo (PR 2074, E900.1618)

## Rodada anterior: reprovado no head `959d0d06d55a9703dc47752e5196f4aa5e4b9914`

### Achados daquela rodada
- A1 (bloqueante) hooks/recibo.py:128 · O custo da leitura para trás cresce com o quadrado: cada chamada que cita o contador refaz `linha_do_contador` sobre tudo o que já foi achado. Com 7 MB levou 21 s; o prazo do hook é 10 s. Não há teto de bytes nem de tempo.
- A2 (bloqueante) hooks/recibo.py:159 · A leitura para trás pode passar da fala do dono que está na janela: `linhas_do_fim` parte a linha com `splitlines()`, a fala não é reconhecida, e vale o contador de outra rodada. Na base, a mesma entrada volta.
- A3 (recomendado) hooks/recibo.py:160 · O recibo segue procurado só nos 4 MB: agente sem recibo antes da janela, no mesmo turno, voltava na base pela cobrança do contador e agora passa. Está em docs/hooks.md como limite; falta um teste que fixe a escolha.
- A4 (recomendado) hooks/recibo.py:121 · `json.loads` recebe bytes e pula a linha com byte inválido; `rodada` decodifica com `errors="replace"`. As duas leituras devem tratar a mesma linha do mesmo jeito.

### Sondas daquela rodada
- S1 · rodada sem contador, 3000 pares de chamada e resultado, cada chamada cita `bin/forge-contador` sem o quadro, 7 MB · espera: volta em menos de 10 s · obtido: volta em 21,12 s (base: 0,19 s)
- S2 · a mesma rodada com 12000 pares, 15 MB · espera: volta em menos de 10 s · obtido: não terminou em 60 s
- S3 · rodada sem contador, 20000 pares, 1 em 10 cita `bin/forge-contador`, 21 MB · espera: volta em menos de 10 s · obtido: volta em 46,51 s
- S4 · contador de outra rodada, 4 MB, fala do dono com separador de linha Unicode dentro da janela, fala final com a linha antiga · espera: volta · obtido: passa (base: volta)

### Parecer daquela rodada
Reprovado por A1 e A2. O objetivo está certo e o caso comum funciona: o contador da rodada, antes dos 4 MB, passa a valer.

**A1.** O caso linear cabe no prazo: 256 MB em 7,5 s e 704 MB, em linhas de 1 MB, em 4,0 s. O que estoura é o número de chamadas que citam o contador vezes o de registros. Com 20000 pares e 1 citação em 50 (21 MB), foram 9,28 s, no limite. Sugestão: guardar os resultados por `tool_use_id` uma vez só, conferir apenas a chamada achada que casa `CONTADOR`, e pôr um teto de bytes ou de tempo, abaixo do prazo do hook, que ao vencer devolve None (a fala volta). Pede teste do teto e teste de que o trabalho não cresce com o quadrado, sem depender do relógio.

**A2.** Sugestão: partir as linhas só em `\n` nas duas leituras, ou começar a leitura para trás no fim do arquivo. Pede teste com a fala do dono dentro da janela.

**Conferido**
- Linha cortada pela janela: entra inteira, sem esconder nem inventar chamada. Também deram o esperado linhas vazias, fim sem quebra de linha, JSON que não é objeto, chamada só citada em texto ou em resultado, e fala do dono em lista ou maior que a janela.
- Texto da recusa: curto e claro, em português simples.
- Testes do diff e `test_hook_recibo`: 76 testes, OK.
- Mutantes do diff: 19, verdes no CI deste head. `forge-mutante --cobertura` dá as condições novas como cobertas.
- Mutantes antigos do `hooks/recibo.py`: o trecho de cada um segue no arquivo uma vez só.
- Arquivo em comum com a `develop` depois da base (PRs 2070 e 2072): nenhum.

**Não verificado**
- Os mutantes antigos não foram executados: o `forge-mutante` recusou por falta de CPU, e o CI só roda as specs do diff.
- O custo de 0,13% é medida do autor e não foi refeito; ele não cobre o caso de A1.

CI daquele head: verde.

## Segunda rodada: reprovado no head `f3202f15531ea8c6b686ca9acee0c875c62d11a1`
Delta lido: `959d0d06d..f3202f155`, 6 arquivos (o hook, o teste dele, as duas specs de mutantes, `docs/hooks.md` e o fragmento).

| Achado anterior | Situação |
|---|---|
| A1, custo com o quadrado e sem teto | Fechado. O contador é procurado no máximo duas vezes, e há teto de 32 MB e de 100 mil linhas. As entradas de S1 a S3 voltam em 0,4 a 0,8 s. |
| A2, leitura que passa da fala do dono | Fechado. A linha só acaba em `\n`. A fala do dono com U+2028 volta, dentro dos 4 MB e antes deles. |
| A3, agente sem recibo antes dos 4 MB | Fechado para a rodada lida inteira: agora volta pelo recibo. Com o contador nos 4 MB, segue o limite da base, escrito em `docs/hooks.md`. |
| A4, byte inválido lido de dois jeitos | Fechado. Há uma leitura só. |

### Achados da segunda rodada
- A5 (bloqueante) hooks/recibo.py:171 · `principal` passou a chamar `conferir`, e `falhas` ficou só para os testes. O fixture `recibo/erro-interno` força o erro em `falhas`, que o hook já não usa: obtém 2 e espera 0. O CI deste head está vermelho (suíte 3.12, parte 4/10).
- A6 (recomendado) hooks/recibo.py:160 · O pior caso dentro do teto passa dos 3,3 s do PR: 99 mil textos curtos do Jarvis, 30 MB, levam 7,9 s com a máquina carregada, na conferência de idioma. O prazo é 10 s. Corrija o número no PR ou limite os textos conferidos.

### Sondas da segunda rodada
- S1 · fixture `tests/hooks/recibo/erro-interno.json`, erro forçado em `falhas` · espera: código 0 e `recibo RuntimeError` no erros.log · obtido: código 2, a fala volta, sem linha no erros.log

### Parecer da segunda rodada
Reprovado por A5. Os dois bloqueantes anteriores estão fechados; falta só este, que o conserto trouxe.

**A5.** A falha se repete fora do CI: `tests.test_hooks.Hooks.test_fixtures_fatia_2` falha igual na cópia de revisão. O comportamento do hook está certo: com o mesmo erro forçado em `conferir`, ele sai 0 e registra no erros.log. O que se perdeu foi a prova. Sugestão: uma função só, `falhas`, que devolve `(motivos, dica)` e é a que `principal` chama; os testes que usam só os motivos pegam o primeiro item. Assim o fixture fica como está e some a função que só teste usa.

**Perguntas do pedido**
- Teto vencido: a fala volta. Conferido com o contador além de 32 MB e com uma linha única de 40 MB.
- Trabalho: cresce em linha reta. Há teste que conta trabalho, sem relógio.
- Custo: pela medida do autor, a soma das 360 paradas caiu de 11,4 s para 10,2 s de CPU, dentro do limite de 0,5%. A ressalva (até 0,24 s na parada que lê além dos 4 MB) cabe no total. Uma rodada de 27 MB com resultados grandes levou 0,23 s aqui.
- `afrouxamento real:` não. Das entradas sondadas, só deixa de voltar a fala com o contador e o recibo da própria rodada, que é o objetivo.

**Conferido**
- `tests.test_recibo_le_a_fala_certa` e `tests.test_hook_recibo`: 89 testes, OK.
- 18 entradas no hook da base e no novo, com a máquina carregada: nenhuma passou de 10 s e nenhuma deu erro interno.
- Mutação das duas specs do diff: verde no CI deste head.
- Mutantes antigos de `hooks/recibo.py`: o trecho de cada um segue no arquivo uma vez só.
- Junção com a `develop` de hoje: sem conflito.

**Não verificado**
- A medida das 360 paradas não foi refeita.
- Os mutantes antigos não foram executados.

CI daquele head: vermelho na suíte (python 3.12, parte 4/10), pelo A5, e por isso na `bateria`; os outros checks que rodaram estavam verdes.

## Terceira rodada: reprovado no head `613250040661c3cee557afa96c51ba147cdf61e9`
Delta lido: `f3202f155..613250040`, 1 commit, 8 arquivos (o hook, dois testes, três specs de mutantes, `docs/hooks.md` e o fragmento).

| Achado anterior | Situação |
|---|---|
| A5, o caso do erro interno sem alvo | Fechado. `principal` chama `falhas`, a função que o caso força. O caso não mudou e passa aqui e no CI. |
| A6, pior caso do tempo | Fechado. O PR traz 7,9 s a 8,2 s. |

### Achados da terceira rodada
- A7 (bloqueante) tests/test_recibo_le_a_fala_certa.py:272 · O teto de bytes ficou sem prova: o mutante que o tira sobrevive no CI. O resto do arquivo vira uma linha ilegível, e a guarda nova já devolve a fala. O teste precisa do teto caindo dentro da linha do dono, a primeira do arquivo.
- A8 (bloqueante) tests/mutantes/v052-recibo-causas-restantes-2.json:4 · A condição `(texto_do_dono(registro) or "").strip()` saiu de `rodada` sem mutante nem isenta, e a `catraca (conferência)` reprova por R-QA. Ela foi para `abre_rodada`, já coberta por mutante: declare a isenta com esse motivo.

### Sondas da terceira rodada
- S1 · fala do dono de 5 mil caracteres na 1ª linha, contador depois dela, mais de 4 MB, teto de bytes caindo dentro dessa 1ª linha · espera: volta, e passa sem a guarda do teto · obtido: volta com a guarda e passa sem ela

### Parecer da terceira rodada
Reprovado por A7 e A8. O comportamento do hook está certo nos dois; falta a prova, e o CI do head está vermelho por isso. Nenhum dos dois pede mudança em `hooks/recibo.py`.

**A7.** A guarda do teto não sobra: a S1 mostra que, sem ela, a mesma entrada passa. Só o teste deixou de distinguir, porque o conserto criou uma segunda guarda que cobre a entrada antiga.

**A8.** `forge-mutante --cobertura` na cópia de revisão dá a mesma linha do CI, e só ela. Não é caso de rótulo.

**Perguntas do pedido**
- Textos conferidos sem teto: aceitável, não segura o merge. O pior caso é forçado, com uns 30 MB de texto do Jarvis numa rodada só. A maior parada real medida leva 0,24 s. A folga até os 10 s é pequena, então um teto para os textos conferidos vale um cartão.
- `afrouxamento real:` não nos casos do pedido. Contador de outra rodada, agente sem recibo na rodada lida inteira e fala sem a linha do contador seguem voltando. Uma ressalva recomendada, de caso raro, vai só no relatório.

**Conferido**
- Testes do diff, `test_hook_recibo` e `test_fixtures_fatia_2`: 97 testes, OK, 1 pulado.
- 11 entradas no hook da base, no do head anterior e no novo. Antes dos 4 MB, a fala do dono com imagem, a começada por `<` e a colada a um registro truncado passavam no head anterior e agora voltam. A rodada aberta por fala com meio par substituto agora passa.
- Mutantes de `hooks/recibo.py`, antigos e novos: o trecho de cada um dos 77 está no arquivo uma vez só.
- Junção com a `develop` de hoje: sem conflito.

**Não verificado**
- As 360 paradas reais não foram refeitas.
- Os mutantes antigos fora das specs do diff não foram executados.

CI daquele head: suíte verde nas dez partes, instalação verde. Vermelhos: a mutação de `v052-recibo-causas-restantes.json`, pelo A7, e a `catraca (conferência)`, pelo A8; por eles, também a `bateria` e a `catraca`.

## Quarta rodada: aprovado no head `869d5a0fa57d1d393552ddcecd2fc454e83e8159`
Delta lido: `613250040..869d5a0fa`, 3 commits, 7 arquivos (o hook, o teste dele, três specs de mutantes, `docs/hooks.md` e o fragmento).

| Achado anterior | Situação |
|---|---|
| A7, teto de bytes sem prova | Fechado. O teste põe o teto dentro da linha do dono, a primeira do arquivo, como na sonda da terceira rodada. A mutação dessa spec está verde no CI. |
| A8, condição movida sem mutante nem isenta | Fechado. A isenta está declarada, e a `catraca (conferência)` está verde. |

### Sondas da quarta rodada
- S1 · mais de 4 MB, saída de comando local e depois o contador, ambos antes dos 4 MB do fim · espera: volta, como na base · obtido: volta (head anterior: passa)
- S2 · a mesma rodada, com agente sem recibo antes da saída de comando · espera: volta, como na base · obtido: volta (head anterior: passa)
- S3 · a mesma rodada, com agente sem recibo nos 4 MB do fim · espera: volta pelo contador e pelo recibo, como na base · obtido: volta pelos dois

### Parecer da quarta rodada
Aprovado. Os dois bloqueantes estão fechados, e o conserto não trouxe defeito novo.

**Perguntas do pedido**
- Fala começada por `<` antes dos 4 MB: volta como na base. Foram 80 entradas no hook da base, no do head anterior e no novo: 10 tipos de registro em 8 posições. Com a começada por `<` antes dos 4 MB, em texto ou em lista, o resultado é igual ao da base nas 6 posições, e nenhum recibo devido some.
- Isenta nova: o motivo é verdadeiro com a base do PR. A condição da linha 44 da base está em `abre_rodada`, com o mesmo texto e o mesmo `strip`. Um mutante cobre a fala em branco, e outro, a parada na fala do dono; os dois morrem no CI.
- `afrouxamento real:` não neste delta. Ele só faz voltar mais falas que o head anterior. Uma ressalva de fora do delta vai só no relatório.
- Custo: aceito. O +1 ms com 3 MB é ruído da medida. Refeita aqui, em 24 rodadas alternadas, a CPU do processo teve mínimo de 65,3 ms na base, 64,4 ms no head anterior e 63,2 ms no novo; medianas de 74,7, 70,7 e 73,1 ms, com desvio de 6 a 8 ms. Nos 4 MB do fim, o delta só acrescenta uma comparação por registro. Contra a base, que é a referência do teto de 0,5%, não há aumento medido nesse caso.
- Custo da rodada de 28 MB com o contador antes dos 4 MB: mediana de 278 ms, contra 284 ms no head anterior e 79 ms na base. É o preço da leitura maior, já aceito na segunda rodada.

**Conferido**
- Testes do diff, `test_hook_recibo` e `test_fixtures_fatia_2`: 95 testes, OK, 1 pulado.
- `forge-mutante --cobertura` com a base do PR: toda condição mudada coberta, e a da base isenta.
- As quatro specs de mutantes do diff: verdes no CI deste head.
- `docs/hooks.md` e o texto do PR descrevem o comportamento novo.
- Junção com a `develop` de hoje: sem conflito.

**Não verificado**
- As 360 paradas reais não foram refeitas: a soma de CPU segue a da medida do autor na volta 1.
- Os mutantes antigos fora das specs do diff não foram executados.

CI daquele head: verde.

## Revalidação no head `767a39785be43cf745c61c6a9583ae9b0c6ad354`
Delta lido: `869d5a0fa..767a39785`, 2 commits, 8 arquivos (o hook, o teste dele, quatro specs de mutantes, `docs/hooks.md` e o fragmento).

O parecer anterior não tinha achado aberto. A ressalva que foi só no relatório está fechada: a fala do dono que o hook não lê, nos 4 MB do fim, impede a leitura para trás.

## Sondas
- S1 · contador, mais de 4 MB, mensagem do dono no meio do turno, fala final com a linha antiga · espera: volta, como na base · obtido: volta (head anterior: passa)
- S2 · mensagem do meio do turno e depois o contador, ambos antes dos 4 MB do fim · espera: passa, o contador é posterior · obtido: passa
- S3 · 40 mil transcritos sorteados, com a leitura do fim reduzida, na base, no head anterior e no novo · espera: nenhum contador anterior a uma fala do dono passa onde a base recusava · obtido: 0 no novo (head anterior: 2765)

## Parecer
Aprovado. O conserto faz o que o pedido diz e não trouxe defeito novo.

- ci: 767a39785be43cf745c61c6a9583ae9b0c6ad354 verde

**Perguntas do pedido**
- O contador certo: sim. Nos 40 mil transcritos, com 16 formas de entrada do dono e 12 de outros registros, em ordem sorteada, todo contador que deixou de ser cobrado em relação à base (2165 casos) foi rodado depois da última entrada do dono.
- Recibo falso do cartão: não volta. O contador da própria rodada, antes dos 4 MB, segue valendo. Só é cobrado de novo na rodada longa com uma entrada em dúvida, como na base; `docs/hooks.md` diz isso.
- Cobrança nova em relação à base: 1784 casos, todos com fala de meio par substituto no transcrito, que na base dá erro interno e cala o hook.
- Custo: dentro do aceito. Com 3 MB, mediana de CPU de 82,5 ms, contra 78,0 ms no head anterior e 84,4 ms na base, com desvio de 5 a 6 ms. Com 28 MB e o contador antes dos 4 MB, 312,8 ms, contra 303,9 ms e 89,4 ms: é a leitura maior, já aceita.
- `afrouxamento real:` não. Nenhuma fala sorteada que voltava no head anterior passa no novo, e 2683 que passavam agora voltam.

**Conferido**
- Testes do diff, `test_hook_recibo` e `test_fixtures_fatia_2`: 99 testes, OK, 1 pulado.
- S1 e S2 no hook inteiro, em subprocesso, com mais de 4 MB.
- `forge-mutante --cobertura` com a base do PR: toda condição mudada coberta. A isenta da rodada anterior saiu, e a `catraca (conferência)` está verde.
- As quatro specs de mutantes do diff: verdes no CI deste head.
- Junção com a `develop` de hoje: sem conflito.

**Não verificado**
- As 360 paradas reais não foram refeitas: a soma de CPU segue a da medida do autor na volta 1.
- Os mutantes antigos fora das specs do diff não foram executados.
- O sorteio da S3 chamou a função de conferência no próprio processo, não o hook em subprocesso.
