---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-seguranca-sem-codigo
commit: e48bdef3e23460d51bc2d37e2b52092ce6c02d60
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, item I-054 (E900.2022, PR 2126)

**Veredito:** aprovado, sem achado. **Afrouxamento real: não:** a mudança só acrescenta recusa; a resposta do hook vem primeiro e nenhuma recusa da develop se perdeu na comparação abaixo. O rótulo é pedido porque o arquivo é protegido.

Delta lido: bfc26bda4011fd0be267f880bddc01cf1aea3422..e48bdef3e23460d51bc2d37e2b52092ce6c02d60, inteiro.

Gatilhos: controles do Forge (arquivo protegido pela catraca).

- ci: e48bdef3e23460d51bc2d37e2b52092ce6c02d60 verde

## Achados

## Sondas

## O que foi conferido
- **Brief de código ou de volta:** o arquivo de código ou de workflow declarado à segurança é recusado com o motivo (`bin/forge-check:11016` e `bin/forge-check:11056`). A pasta de pareceres, o modelo de ameaças, o teste-oráculo e o brief de review seguem aceitos.
- **Nenhuma recusa perdida:** comparei a develop (bfc26bda4) com o head em 21762 respostas da conferência de escrita (todos os papéis, 31 caminhos, todos os tipos de brief, com e sem branch). Nenhuma recusa sumiu e nenhuma mensagem do hook foi trocada; só mudaram respostas da segurança, nos briefs de código e de volta.
- **Volta gerada:** o achado em código ou workflow vai à lista "De outro papel", com o motivo (`bin/forge-check:6317`); para quem implementa, ele continua no trabalho. Em 806 comparações do motivo, nenhum da develop se perdeu. Sondei bloqueante, recomendado incluído, caminho com `..`, arquivo na raiz e arquivo que o hook já barra: nenhum achado sumiu, e a conferência do brief gerado não acusou achado faltando nem escrita barrada.
- **Falha fechada:** erro na leitura do hook ou do papel vira recusa ou motivo à vista, nunca aceite. O tipo do brief sai do cabeçalho e substitui qualquer seção de mesmo nome no texto.
- **Limite conhecido:** a conferência é ajuda na montagem do brief, não barreira de escrita. Duas melhorias de cobertura da rodada passada ficaram em ideias de propósito: não são regressão nem têm caminho de ataque.
- **Texto do PR:** o título, o corpo, o fragmento e as mensagens de commit são neutros.

## CI e testes
No head revisado, as 10 partes da suíte, o teto de pulados, a instalação e a mutação terminaram verdes; os 17 mutantes das duas listas novas morreram, pelo registro do CI. Só faltam os checks que esperam parecer ou rótulo. A lista antiga de mutantes voltou a ser igual à da develop. Aqui rodaram os 26 testes dos dois módulos da regra e da volta, verdes, e as sondas próprias em repositório de mentira.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta passada.
