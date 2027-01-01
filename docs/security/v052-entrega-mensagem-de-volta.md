---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-mensagem-de-volta
commit: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052-entrega-mensagem-de-volta (PR 2076, E900.1624)

Duas rodadas. A que vale é a segunda, no fim do arquivo, sobre o head 1e46d0aa.

## Rodada 1 (head fa188ff4, aprovado)
A conferência da entrega ganha uma linha `causa:` informativa, e o selo passa a ler o parecer mais novo entre a branch local e a do servidor. Nenhum controle perde força. O CI daquele head estava verde.

Afrouxamento real: não. O veredito da entrega não muda. O selo deixa de recusar só o parecer que a mesma branch no servidor, contendo a local, já traz como desta branch; a entrega continua conferindo esse parecer.

## Achados da rodada 1
- A1 (recomendado) bin/forge_parecer_de_volta.py:63 · o valor de `branch:` do parecer sai na linha `causa:` sem limite de forma nem de tamanho (200 mil caracteres saíram inteiros). O veredito não muda. Correção: imprimir só o valor com forma de nome de branch, cortado; senão, `branch:` inválida.

## O que foi conferido na rodada 1
- **Parecer do servidor só vale se contém o local:** a local tem de ser ancestral da remota da mesma branch; divergentes, ou com o git que falha, só a local conta. O apagado ou sem `branch:` no servidor não encobre o da local.
- **Selo que passa não é entrega aceita:** com a reescrita só no servidor e sem brief selado do portão, o selo não recusa, mas a entrega segue exigindo o `Revisar-sha:` selado.
- **Recusas novas no selo:** o nome com caractere de controle, que não chega ao git, e o parecer que passou a ser de outra branch no servidor.
- **Nome hostil na mensagem:** quebra de linha, sequência de terminal, bidi, largura zero e NEL saem como espaço, numa linha só; nenhum forjou a linha `resultado:`.
- **Campos do parecer:** `tipo:` só é impresso se for um dos quatro conhecidos; `commit:`, só se for hexadecimal, e só assim chega ao git.
- **Veredito:** a linha nova é informativa e só nasce depois de uma recusa. Todas as sondas de recusa deram rc 1.

## Rodada 2 (head 1e46d0aa, aprovado)
Delta lido: fa188ff4 até 1e46d0aa, dois commits, em `bin/forge-check` (só a chamada), `bin/forge_parecer_de_volta.py`, testes, mutantes e o fragmento do changelog.

- ci: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795 verde
- afrouxamento real: não. Em `bin/forge-check` só muda a chamada que acrescenta a linha `causa:`; nenhuma condição de aceite nem de recusa foi tocada.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`)

## Achados
- A2 (recomendado) bin/forge_parecer_de_volta.py:48 · não explorável: a recusa do selo ainda imprime o `branch:` do parecer sem corte (200 mil caracteres, reproduzido). Controle já sai limpo, e a recusa não muda. Correção: usar `branch_impressa` também ali.

## Sondas

## Detalhe dos achados
A1 fechado: `bin/forge_parecer_de_volta.py:81` só imprime o valor com forma de nome de branch, cortado em 100 caracteres. Com 200 mil caracteres, a maior linha da saída teve 327. Bidi, largura zero, NEL, crase, `$(...)`, hífen inicial e `../` saíram como `branch:` inválida. Testes: `test_branch_sem_forma_de_nome_nao_e_impressa` e `test_branch_longa_sai_cortada`.

A2: é o resto do A1, que o detalhe da rodada 1 já citava. Severidade informativa, esforço P, dono: o autor do PR. Sem caminho de ataque: quem escreve o parecer só alonga a mensagem de uma recusa que continua de pé.

## O que foi conferido na rodada 2
- **A causa não aceita parecer recusado:** a função devolve só linhas informativas e só age depois de uma recusa (`bin/forge_parecer_de_volta.py:76`). Nas sondas com `branch:` de outra, `commit:` sem selo ou `commit:` de outra forma, o rc foi sempre 1 e nenhuma linha de resultado foi forjada.
- **O selo suposto não vaza para o veredito:** `bin/forge_parecer_de_volta.py:94` pergunta à regra da entrega se o parecer passaria caso o `commit:` dele fosse selado. A resposta só escolhe o texto da causa; o aceite já foi decidido antes, com os `Revisar-sha:` selados de verdade.
- **`commit:` hostil:** opção do git, `HEAD`, `:/texto`, `$(...)`, maiúsculas e 41 dígitos não geram causa e não chegam ao git por ela. Zeros, sha curto e sha desconhecido dão "não tem brief selado", sem erro cru.
- **A saída indicada não enfraquece o portão:** pede o brief selado ou o parecer do código novo. Veredito trocado, veredito inválido e outro `pedido:` não recebem a sugestão do selo.
- **Testes do diff:** 55 verdes aqui. Suíte e mutação: as do CI no mesmo head.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas em repositório descartável e os dois módulos de teste do PR. Varredura de segredos local não rodou; o diff não traz credencial, pela leitura.
