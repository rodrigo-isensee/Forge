---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1032 (PR 1994, revalidação)

## Achados
- A4 (recomendado) bin/forge-atualizar:313 · cópia parcial em outra branch: a develop local avança antes de se saber se os arquivos dela vêm; se não vêm, o comando para, e a develop já avançou (reproduzido). Na própria develop ele segue com a antiga. Sugestão: trazer os arquivos antes do `update-ref`.

## Parecer
Aprovado, sem bloqueante. Delta lido: 046a2774df333940fae0af10f7b6d047728f9c6b..ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc, só código, testes, specs e changelog.

afrouxamento real: não. Nenhum controle fica mais fraco: a recusa passa a cobrir também o segundo endereço de busca (`fetch.bundleURI`), a leitura local deixa de buscar quando a cópia troca o endereço, e o que falta na cópia parcial vem pela rede do usuário antes da mesclagem e da troca de branch.

**Recomendados do parecer anterior**
- A1, fechado: o que fazer vem antes da lista de chaves e cabe no registro da abertura, medido depois do corte de 160 caracteres e com o prefixo do registro.
- A2, fechado: `git://` e ajudante próprio são ditos na falha, com o comando para trocar, e o changelog conta.
- A3, fechado: a docstring de `git_da_copia` diz que a leitura local não atualiza nada e depende de uma busca aceita antes, e lista os limites da função.

**Parar ou seguir na cópia parcial.** É o comportamento certo.
- Faltam os da develop local: para antes do ponto de retorno e da troca do plugin. A branch do upgrade nasce dessa develop; seguir deixaria a troca de branch buscar pela rede da cópia ou falhar com o plugin já trocado.
- Faltam os da develop remota: segue com aviso. A atualização não depende deles, e a mesclagem pode ser feita depois.
- Sem develop local, a branch nasce da atual, sem troca para outra: não há o que trazer, e o comando não para.
- A mensagem diz o que faltou, o que fazer e o que não mudou. O A4 é a única diferença entre os caminhos; o aviso do avanço sai antes, e nada se perde.

**Cópia comum (completa).** Nada muda no resultado: a função só lê e devolve que está tudo ali. O custo medido foi de 0,01 s sem diferença e de 0,21 s com 1916 arquivos mudados, com até quatro leituras por atualização quando há uma só base comum.

**Specs.** As guardas novas têm mutante e teste do ramo de falha, e as linhas que mudaram foram acompanhadas sem perder mutante. Código do PR: 111 linhas novas em `bin/`, dentro do teto. O caso sem teste (várias bases comuns, com bases próprias) está dito no PR.

**Provas**
- `python3 -m unittest -q tests.test_rede_neutra_resto`: 24 testes, OK. Os casos de cópia parcial conferem, com o git comum, que a isca funciona.
- As cinco specs do diff passaram na mutação do CI; suíte, instalação e catraca verdes. Pendente só o check que espera este parecer.
- O A4 e os tempos saíram de sonda em repositório descartável e na cópia de revisão; nenhuma atualização de verdade foi rodada.

- ci: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc verde
