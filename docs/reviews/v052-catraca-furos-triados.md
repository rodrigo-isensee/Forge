---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-furos-triados
commit: e9d64643b9a3802947316de9773641c26e090340
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 E900.1633, grafias e usos que ainda passavam na catraca (PR 2081)

## Rodada 1, no head 40761903d66e05f3bdbd3b6d2955178c7b457c92
Aprovado, sem achados, com o CI desse head verde. O PR faz o que o corpo diz: acrescenta recusa em três pontos de `tests/catraca.py` e não tira nenhuma.

Afrouxamento real nesse head: não. As duas leituras antigas da declaração seguem iguais e a nova só soma recusa; a lista de etiquetas que escondem conteúdo e a de usos contados só crescem. Nenhum teste nem mutante saiu. O rótulo é pedido só porque o PR muda `tests/catraca.py`.

Comparação do código da base `12d03eff7ba42159a8488436aa83011ae55972f7` com o desse head, lado a lado, com a mesma entrada:

- **Variantes:** as 16 grafias da declaração, o item dentro de `rp` e as duas funções da família `spawn` passam na base e são recusados no head (19 de 19).
- **PR legítimo:** nos 400 PRs mais recentes, nenhuma resposta mudou na declaração, no item da lista nem nas seções. Em 21 formas escritas à mão da linha do modelo e de prosa (negrito, código, link, caixa de tarefa, tabela, comentário), também nenhuma mudou.
- **Nada passa a ser aceito:** em 40.000 corpos sintéticos, zero casos recusados na base e aceitos no head; 368 declarações, 27 itens e 40 seções passaram a ser recusados.
- **Tempo:** o maior corpo que o GitHub aceita, feito só de peças repetidas, responde em até 0,03 s.

**Os seis mutantes que mudaram de teste** (RD-M10, RD-M11, RD-M13, M28, M29 e M62) morrem nesse head. Cada um cai por asserção, sem erro de execução, no caso do teste novo que corresponde à sua guarda. Com o teste antigo, os seis sobreviveriam, porque a leitura nova cobre o caso; por isso a troca era necessária. As guardas e as trocas declaradas são as mesmas.

**Cobertura de mutantes com a base do PR:** `bin/forge-mutante --cobertura --base 12d03eff7ba42159a8488436aa83011ae55972f7` e `--conferir` saem com 0; as duas condições mudadas têm mutante declarado. As quatro specs do diff estão verdes no CI desse head.

**Testes do diff:** `tests.test_catraca_mensagens` e `tests.test_catraca_corpo_do_pr`, 24 testes, OK.

**Texto e tamanho:** o fragmento do changelog e o corpo do PR descrevem o que o código faz. `tests/catraca.py` tem 23 linhas a mais e 7 a menos, num comportamento só.

## Rodada 2, no head e9d64643b9a3802947316de9773641c26e090340
Aprovado, com um achado recomendado. Delta lido: `40761903d..e9d64643b`, três commits em sete arquivos (`tests/catraca.py`, dois arquivos de teste, três listas de mutantes e o fragmento do changelog).

- ci: e9d64643b9a3802947316de9773641c26e090340 verde

Ficam à espera só os checks do parecer e do rótulo.

afrouxamento real: não. As duas leituras antigas da declaração seguem iguais às da develop, e as duas da leitura nova só somam recusa. A lista de usos contados só cresce. Nenhum teste nem mutante saiu. O rótulo é pedido só porque o PR muda `tests/catraca.py`.

## Achados
- A1 (recomendado) tests/catraca.py:2678 · a leitura do link ainda não cobre a família inteira: restam formas que a página mostra iguais e que passam, também na develop; não é regressão, e o passo de regras segue pedindo o rótulo pelos arquivos do diff; as entradas estão no relatório da etapa

## O que foi conferido na rodada 2
**Achados anteriores:** o review não tinha nenhum aberto. Os dois da segurança (a linha do rótulo e os usos que criam processo) têm conserto no delta, e as formas que viraram caso de teste são recusadas. Se a família fica fechada para a segurança, quem diz é a revalidação dela.

**PR legítimo:** nos 1.500 PRs mais recentes, a resposta da declaração é a mesma na develop, no head anterior e neste. Em 21 formas da linha do modelo e de prosa com link, imagem e nota, nenhuma passou a ser recusada.

**Nada passa a ser aceito:** em 24.524 corpos sorteados, zero casos recusados na develop e aceitos no head; 156 passaram a ser recusados. Contra o head anterior da branch, dois casos mudaram de recusado para aceito. Nos dois há um colchete escapado, que não abre nem fecha link: a recusa anterior era engano, e a develop também os aceita. A frase do corpo do PR de que nada afrouxou contra o commit anterior vale para o sorteio do autor, não em geral.

**Mutantes:** os 48 das três listas novas, aplicados um por vez numa cópia, morrem por asserção, sem erro de execução, no caso que corresponde à guarda declarada, inclusive o que tinha sobrevivido no CI da volta 1. `bin/forge-mutante --conferir` sai com 0, e a mutação das seis listas do diff está verde no CI do head.

**Testes do diff:** `tests.test_catraca_mensagens` e `tests.test_catraca_corpo_do_pr`, 28 testes, OK.

**Tempo:** em 134 corpos no tamanho máximo do GitHub, feitos de peças repetidas, a pior resposta levou 0,30 s.

**Texto e tamanho:** `tests/catraca.py` tem 37 linhas a mais e 7 a menos no PR inteiro. O fragmento do changelog descreve o que o código faz. No corpo do PR, a frase de que o modo largo cobre o resto da família vai além do que o código faz (achado A1).
