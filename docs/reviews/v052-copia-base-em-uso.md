---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.832 (PR 1961)

## Achados
- A1 (recomendado) bin/forge-copia:2741 · segue da rodada anterior: sobra sem objects/ no .lixo/ faz o --desligar recusar e mandar usar o limpar, que nela sai 2. O texto não cita o varrer --apagar, que tira a sobra já conferida, nem que a fica-* sai à mão. A base segue inteira.

## Parecer
Aprovado. O delta resolve o A2 da rodada anterior e os três recomendados da segurança, sem achado novo. O A1 não era desta volta e segue para depois do merge.

## Revalidação (E900.832)
Delta lido: de `9a2dba11d0c98175170def817574c491624bff4c` a `1e9124a9a1797ba5945e9f8152f3890e9cbd8d22`, pelo `forge-check parecer delta`.

- **A pilha dá o mesmo resultado que a recursão.** As duas versões foram comparadas em 400 grafos sorteados (1179 consultas), com ciclo, link, caminho relativo, linha vazia, comentário, pasta que falta, FIFO, aspas e byte nulo, e com a memória compartilhada entre as cópias em ordem sorteada. Nenhuma divergência entre segurar e não segurar a base. Em 9 consultas mudou só o motivo (usa a base ou não se lê), porque a ordem da visita mudou; os dois contam como dependente.
- **O que fica guardado não esconde dependente.** `lidas` guarda o que cada pasta cita, nunca o veredito; `vistas` nasce de novo a cada cópia. A leitura que falha não é guardada: cada cópia que chega à pasta ilegível falha por conta própria e entra na lista.
- **A corrente longa** deixa de sair por exceção e passa a contar como dependente.
- **A recusa com a base ausente** diz "já não existe" e sai 2; com a base no lugar, segue dizendo "segue no lugar".
- **O texto do erro** sai escapado nos dois lugares que o mostram, e a receita diz onde rodar o git da cópia.
- **Mutantes:** os que mudaram seguem a mesma guarda no código novo, e as guardas novas têm os seus.

## A procura de dependentes (rodada E900.815)
- **Direta:** o caminho do `alternates` é resolvido (link e relativo inclusive) e comparado com a pasta da base.
- **Por outra pasta de objetos:** segue o `alternates` do `alternates`, como o git; o ciclo e a linha vazia terminam.
- **Por worktree:** o `.git` arquivo leva ao gitdir e, pelo `commondir`, aos objetos do repositório dono dela, mesmo que ele esteja fora da pasta das cópias.
- **O ilegível conta como dependente:** pasta que não abre, FIFO, `alternates` que é link, caminho entre aspas, byte nulo, `.git` fora da forma e pasta de objetos que falta. Erro não previsto interrompe o comando antes do apagamento.
- **Nada passa a ser apagado:** a conferência vem antes do único trecho que apaga, com a trava da base na mão. Na recusa, nem a sobra `.novo` sai. O `--atualizar` não passa por ela.
- **O que ela não vê** está no `--help` e no PR: cópia em outro lugar ou dentro de outra cópia, repositório nu, submódulo e clone em curso. Nesses casos o resultado é o de antes, não pior.

## A sobra no .lixo/ (rodada E900.815)
O erro é para o lado seguro, e a sobra já sem `.git` não segura a base. A sobra com a marca de conferida sai pelo `varrer --apagar`; a sem a marca volta ao nome e segue ilegível; a `fica-*` só sai à mão. O ensaio completo e o da junção com os PRs 1954 e 1963, nos heads daquele momento, estão no histórico deste arquivo.

## Provas
- **No head:** `tests/test_copia_base_em_uso.py`, 16 testes, OK, com pasta pessoal, de estado e temporária descartáveis. A suíte e as três specs de mutação são as do CI, verdes.
- **Junção com a `develop`** em `8b7f3646e20b671f91674719b06eec331c6732d7`: sem conflito de texto.
- **Tamanho:** 82 linhas de código (80 a mais, 2 a menos), um comportamento só.

afrouxamento real: não. Nenhuma guarda, asserção ou recusa sai; o que era dependente continua sendo, a saída continua 2, e o teste do ciclo ficou mais exigente.

- ci: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22 verde
