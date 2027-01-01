---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-causas-restantes
commit: 767a39785be43cf745c61c6a9583ae9b0c6ad354
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052 (E900.1620, PR 2074, causas restantes do recibo)

Gatilhos: controle do Forge em `hooks/` (`hooks/recibo.py`, conferência da fala no Stop).

O veredito que vale é o da rodada 4, no fim do arquivo (head 767a3978). As rodadas 1 a 3 ficam como registro.

## Rodada 1 (head 959d0d06): resumo
Reprovado por dois defeitos na leitura para trás: o tempo dela passa do prazo do hook (A1) e ela pode aceitar o contador de outra rodada (A2). O caso comum funciona, e a recusa não mostra texto da conversa.

- afrouxamento real na rodada 1: sim, sem intenção. A1 a A4 são casos que a base recusa e aquele head deixava de recusar.
- CI da rodada 1, no head 959d0d06: verde.

## Rodada 1: respostas do brief
1. **Transcrito enorme ou malformado trava ou libera a parada?** Tamanho sozinho, não: 64 MB em 0,37 s, e uma linha única de 300 MB em 1,28 s, as duas com recusa. Muitos registros, sim (A1). Malformado: id que não é texto e aninhamento profundo seguem recusados; linha que as duas leituras tratam de modo diferente pode liberar (A2, A4).
2. **Sai texto da conversa na recusa?** Não. Com marcas na fala do dono, no comando, no resultado, no texto e na fala final, nenhuma apareceu. Da conversa, a recusa só leva a versão e os números da saída do contador, em formato fixo, e a ordem da ferramenta.
3. **Algum controle fica mais fraco?** Sim, A1 a A4.

## Rodada 1: achados
- A1 (bloqueante) hooks/recibo.py:128 · O custo cresce com o quadrado: cada chamada que cita o contador refaz `linha_do_contador` sobre tudo o que já foi lido. Com 5,3 MB levou 31 s (base: 0,16 s), e o prazo do hook é 10 s. Não há teto de bytes nem de tempo.
- A2 (bloqueante) hooks/recibo.py:159 · Fala do dono dentro da janela que `rodada` não reconhece deixa `inteira` falso; a leitura começa antes da janela, passa por ela e aceita o contador de outra rodada. A base recusa a mesma entrada.
- A3 (recomendado) hooks/recibo.py:160 · Agente sem recibo antes da janela: a base recusava pela falta do contador; o head acha o contador e cala, sem conferir o recibo daquele trecho. Dentro da janela, o mesmo caso é recusado.
- A4 (recomendado) hooks/recibo.py:120 · A leitura para trás decodifica a linha de modo estrito e `rodada` tolera byte inválido: a fala do dono nessa linha é pulada, e vale o contador anterior a ela. A base recusa.

## Rodada 1: sondas
- S1 · 4000 chamadas que citam o contador sem o quadro, mais um registro maior que a janela, 5,3 MB · espera: recusa em menos de 10 s · obtido: recusa em 31,25 s (base: 0,16 s)
- S2 · contador de outra rodada antes da janela e fala do dono, não reconhecida por `rodada`, dentro dela · espera: recusa · obtido: saída 0 (base: recusa)

O detalhe e as provas da rodada 1 descrevem código que o commit 00e9f9ad trocou, e saíram daqui.

## Rodada 2 (head f3202f15): resumo
Reprovado, só por A5: a suíte do CI estava vermelha no head, porque o teste que guarda a falha interna do hook perdeu o alvo. Os quatro achados da rodada 1 foram dados por fechados; **a rodada 3 corrige isso no A2**.

- CI do head f3202f15: vermelho na parte 4 de 10 da suíte e, por ela, na `bateria`.
- afrouxamento real na rodada 2: sim, residual e de gravidade baixa (A6).

## Rodada 2: achados
- A5 (bloqueante) hooks/recibo.py:171 · `principal` passou a chamar `conferir`, não `falhas`. O caso `tests/hooks/recibo/erro-interno.json` força o erro em `falhas`, não o alcança mais e reprova no CI (esperado 0, obtido 2). O teste da falha interna do hook ficou sem alvo.
- A6 (recomendado) hooks/recibo.py:58 · Linha ilegível antes da janela é pulada em silêncio. Se um registro truncado ficou colado à fala do dono, ela se perde e vale o contador de outra rodada. A base recusa; dentro da janela, a base já aceitava.
- A7 (recomendado) hooks/recibo.py:65 · Fala do dono com meio par substituto faz `texto_do_dono` falhar, e o `except` de fora descarta a rodada toda: a fala certa volta, sem linha no erros.log. A base calava e registrava o erro.

## Rodada 2: sondas
- S3 · `tests/hooks/recibo/erro-interno.json`, erro forçado em `falhas` · espera: saída 0 e o erro no erros.log · obtido: saída 2, sem registro (base: saída 0, com registro)
- S4 · contador de outra rodada, registro truncado colado à fala do dono, registro maior que a janela · espera: recusa · obtido: saída 0 (base: recusa)
- S5 · fala do dono com meio par substituto e, depois dela, o contador e a fala certa · espera: saída 0 · obtido: saída 2, sem registro (base: saída 0, com registro)

## Rodada 2: estado e respostas
- A1 fechado: S1 recusa em 0,34 s (base: 0,35 s). Há teto de 32 MB e de 100 mil linhas, e o teto vencido recusa.
- A2: dado por fechado só com a fala que traz o separador U+2028. As outras falas que `rodada` não reconhece não foram sondadas dentro da janela.
- A3 fechado: agente sem recibo antes da janela é recusado pelo motivo certo.
- A4 fechado: a fala do dono com byte inválido encerra a rodada, dentro da janela e antes dela.
- A mensagem mais longa não traz texto da conversa. No pior caso forçado, 31 MB de texto corrido, o hook gastou 2,2 s de CPU e 7,9 s de relógio, com a máquina em carga 17 para 4 núcleos; o prazo é 10 s.

## Rodada 3 (head 869d5a0f): resumo
Reprovado, só pelo A2, que seguia aberto. A5 e A7 foram fechados, e o A6, antes dos 4 MB. O A2 não era defeito novo daquela volta: já passava no head f3202f15, e a rodada 2 errou ao dá-lo por fechado.

- CI da rodada 3, no head 869d5a0f: verde.
- afrouxamento real na rodada 3: sim, o A2.

## Rodada 3: achados
- A2 (bloqueante) hooks/recibo.py:66 · Fala do dono com imagem, documento ou começada por `<`, ou linha ilegível, dentro dos 4 MB do fim é pulada, e a leitura segue para trás: vale o contador de outra rodada, gravado antes dos 4 MB. A base recusa.
- A8 (recomendado) hooks/recibo.py:129 · não explorável: chamada do contador com `id` em lista, antes dos 4 MB, dá erro interno e o hook cala; a base, que não lia esse trecho, recusa. O cliente não grava id assim, e dentro dos 4 MB a base já calava.

## Rodada 3: sondas
- S6 · fala do dono, contador, registro maior que 4 MB, fala do dono com imagem e texto, fala final com a linha do contador velho · espera: recusa · obtido: saída 0 (base: recusa)
- S7 · S6 com a fala do dono só com imagem, ou com documento · espera: recusa · obtido: saída 0 (base: recusa)
- S8 · S6 com a fala do dono começada por `<` · espera: recusa · obtido: saída 0 (base: recusa)
- S9 · S6 com um registro truncado colado à fala do dono · espera: recusa · obtido: saída 0 (base: recusa)

## Rodada 3: estado e respostas
- A5 fechado: `principal` chama `falhas` de novo, e a parte 4 da suíte passa no CI.
- A6 fechado antes dos 4 MB; o resto dele, dentro dos 4 MB, é o S9.
- A7 fechado: S5 sai 0, e a mesma fala depois do contador velho recusa.
- A1, A3 e A4 seguiam fechados, com as entradas refeitas.
- Correção mínima pedida no A2: lembrar a dúvida achada nos 4 MB do fim e, sem o contador ali, não seguir para trás.

## Rodada 4 (head 767a3978): resumo
Aprovado. O A2 está fechado na família inteira, e o conserto não trouxe defeito que bloqueie. Ficam duas recomendações sem caminho real (A8 e A9).

Delta lido: 869d5a0f até 767a3978, com `hooks/recibo.py`, `docs/hooks.md`, o teste, as quatro specs de mutação e o fragmento.

- ci: 767a39785be43cf745c61c6a9583ae9b0c6ad354 verde
- afrouxamento real: não. Em nenhuma das 976 combinações o head aceita o que o anterior recusava. Contra a base, ele só aceita a mais o contador da própria rodada, que é o objetivo do PR, e formas que o cliente não grava (A9 e o retorno de carro, abaixo).

## Achados
- A8 (recomendado) hooks/recibo.py:141 · não explorável: chamada do contador com `id` em lista, antes dos 4 MB, ainda dá erro interno, e o hook cala; a base recusa. O cliente não grava id assim. Correção: só contar `id` que é texto.
- A9 (recomendado) hooks/recibo.py:49 · não explorável: mensagem na fila sem `commandMode`, ou com modo novo, não é dúvida, e vale o contador de antes dela; a base recusa. Nos registros deste projeto o campo sempre vem. Correção: dúvida em todo `queued_command` que não é `task-notification`.

## Sondas
- S10 · S6, S7, S8 e S9 refeitas no processo real do hook · espera: recusa · obtido: recusa nas cinco entradas (head anterior: saída 0)
- S11 · S6 com a mensagem do dono no meio do turno, `queued_command` com `commandMode` `prompt` · espera: recusa · obtido: recusa (head anterior: saída 0)
- S12 · S6 com `queued_command` sem `commandMode` · espera: recusa · obtido: saída 0 (base: recusa), é o A9

## Rodada 4: a família do A2
Eixos: 45 formas de fala do dono ou linha ilegível e 16 formas que não são fala dele; 16 ordens de chamada do contador, resultado, registro maior que 4 MB e fala, inclusive a chamada e o resultado separados por ela e duas falas seguidas. São 976 entradas, na base d30ecbb7, no head 869d5a0f e no head 767a3978.

| Pergunta | Resultado |
|---|---|
| Contador de antes da fala que a base recusa e o head aceita | 13, contra 125 no head anterior: 12 do A9 e 1 com retorno de carro no lugar da quebra de linha |
| Entrada que não é fala do dono e impede a leitura para trás | nenhuma |
| Contador de depois da fala que o head recusa | só recusa que a base já fazia, menos 1 com U+2028, que já vinha do head anterior |

O caso do retorno de carro não é achado: o cliente separa registros só por quebra de linha, e o contador dele está nos 4 MB, onde a documentação já diz que vale.

## Rodada 4: respostas do brief
1. **Cada achado está fechado?** O A2, sim. A6 também, agora nos 4 MB (S9). A1, A3, A4, A5 e A7 seguem fechados. O A8 segue aberto, sem caminho real.
2. **O conserto trouxe defeito novo?** Não bloqueante. O custo declarado em `docs/hooks.md:133` é cobrança a mais na rodada longa, igual à da base.
3. **Custo:** 90 mil registros que citam o contador levam 3,6 s de relógio e 0,9 s de CPU; 90 mil mensagens na fila, 3,1 s. O prazo é 10 s.
4. **Sai texto da conversa na recusa?** Não, com marcas na fala do dono, na imagem com texto, na fila, no comando, no resultado, no agente e na fala final.

## Provas
- Testes do diff: `tests/test_recibo_le_a_fala_certa.py`, `tests/test_hook_recibo.py` e `tests/test_corpus_tipos_reais.py`, 101 testes, OK.
- A9: contagem de 20.459 mensagens na fila deste projeto, só nomes de campo e enumerações, sem ler texto: `commandMode` presente em todas, sempre `prompt` ou `task-notification`.
- CI lido no PR, no head: suíte, instalação, catraca e a mutação das quatro specs passam. A suíte e a mutação não foram rodadas aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do hook, sondas locais e os checks do PR. O `gitleaks` não está no ambiente: a varredura de segredos do diff foi só por leitura, sem achado. O diff não toca dependências.
