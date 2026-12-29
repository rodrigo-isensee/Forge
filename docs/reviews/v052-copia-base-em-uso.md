---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 9a2dba11d0c98175170def817574c491624bff4c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.815 (PR 1961)

## Achados
- A1 (recomendado) bin/forge-copia:2738 · reproduzido: sobra sem objects/ no .lixo/ faz o --desligar recusar e mandar usar o limpar, que nela sai 2. O texto não cita o varrer --apagar, que tira a sobra já conferida, nem que a fica-* sai à mão. A base segue inteira.
- A2 (recomendado) bin/forge-copia:2732 · reproduzido: com a base já ausente e uma cópia que aponta para ela, o --desligar sai 2 e diz que a base "segue no lugar", o que é falso. Nada se perde, e o terceiro caminho da recusa serve à cópia; só a frase engana.

## Parecer
Aprovado, com dois recomendados de texto. O `--desligar` não apaga a base enquanto uma cópia, dentro de onde ele procura, ainda lê dela.

## A procura de dependentes
- **Direta:** o caminho do `alternates` é resolvido (link e relativo inclusive) e comparado com a pasta da base.
- **Por outra pasta de objetos:** segue o `alternates` do `alternates`, como o git; o ciclo e a linha vazia terminam.
- **Por worktree:** o `.git` arquivo leva ao gitdir e, pelo `commondir`, aos objetos do repositório dono dela, mesmo que ele esteja fora da pasta das cópias.
- **O ilegível conta como dependente:** pasta que não abre, FIFO, `alternates` que é link, caminho entre aspas, byte nulo, `.git` fora da forma e pasta de objetos que falta. Erro não previsto interrompe o comando antes do apagamento.
- **Nada passa a ser apagado:** a conferência vem antes do único trecho que apaga, com a trava da base na mão. Na recusa, nem a sobra `.novo` sai. O `--atualizar` não passa por ela.
- **O que ela não vê** está no `--help` e no PR: cópia em outro lugar ou dentro de outra cópia, repositório nu, submódulo e clone em curso. Nesses casos o resultado é o de antes, não pior.

## A sobra no .lixo/
A mensagem não precisa mudar neste PR.
- **O que acontece:** a recusa mostra o caminho inteiro, com `.lixo/`, e o motivo da leitura que falhou. O `limpar` nela recusa sem tocar em nada.
- **O que resolve, ensaiado:** a sobra com a marca de conferida sai pelo `varrer --apagar` (com a consulta de processo em uso trocada por uma falsa, porque no sandbox ela segura a sobra). A sem a marca volta ao nome e segue ilegível; a `fica-*` só sai à mão. Citar só o `varrer --apagar` resolveria uma das três.
- **Por que não bloqueia:** o erro é para o lado seguro, e a sobra já sem `.git` não segura a base. Vai como A1, para depois do merge.

## A junção com os PRs 1954 e 1963
- **Heads ensaiados:** 1954 em `61c0b6fd2d5a67996b342b1286a6fa87db82b280`, 1963 em `fd6c838c191a48775a1a46ef0bbfe66585552037`, `develop` em `2c76beee97a8f231f9feb45e9de8363a9a039719`.
- **Resultado:** sem conflito par a par, com a `develop` e com os três juntos. Em `tests/test_testes_tocados.py`, 1961 e 1954 mudam linhas diferentes da mesma lista, e as duas entradas ficam. Na árvore dos três, o plano do `bin/forge-testes` para `bin/forge-copia` é igual à lista esperada, fora os dois oráculos que o próprio teste soma, e o módulo novo passa (12, OK).
- **Ordem:** nenhuma é obrigatória. Sugerida: 1954 (já fora do rascunho), 1961 e 1963, que muda o próprio mapa e fecha melhor com os outros dois dentro.
- **Limite:** `tests/test_testes_tocados.py` não rodou na árvore juntada; essa prova é do CI de cada PR com a `develop` do momento.

## Provas
- **Vermelho antes:** o módulo novo com o `bin/forge-copia` da base-sha falha em 8 dos 12 testes. Os outros quatro guardam o que não podia mudar (sem dependente, desliga) e um dos caminhos de saída.
- **No head:** `tests/test_copia_base_em_uso.py`, 12 testes, OK. A suíte e as três specs de mutação são as do CI, verdes.
- **Tamanho:** 68 linhas de código, um comportamento só.

afrouxamento real: não. Nenhuma guarda, asserção ou recusa sai; o `--desligar` ganha uma recusa, e a lista do mapa de testes só cresce.

- ci: 9a2dba11d0c98175170def817574c491624bff4c verde
