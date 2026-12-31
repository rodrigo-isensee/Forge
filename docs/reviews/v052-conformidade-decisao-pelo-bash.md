---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-decisao-pelo-bash
commit: ea94383a9ba3fb3a6348557c1b411168029fc21b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, frase da decisão do dono escrita num pedido pelo Bash (PR 2044)

## Achados
- A1 (recomendado) hooks/conformidade.py:2940 · `cita_a_decisao` lê a linha do nível 0, e o texto de dentro do `bash -c` não passa pela decodificação do `$'…'`: a frase partida assim no nível de dentro passa (reproduzido). É o limite declarado no PR; `docs/hooks.md` ainda não o cita

## Parecer
Aprovado. Nenhum bloqueante. Lido o diff inteiro contra a develop ae85059e5d84c669901dd5d1289de9eda6cbe410.

- ci: ea94383a9ba3fb3a6348557c1b411168029fc21b verde

afrouxamento real: não. A recusa antiga (pedido com linha protegida) segue igual e vem antes da nova; o parâmetro `pela_ferramenta` só dispensa a checagem nova, nunca a antiga nem a política de caminhos. O diff só acrescenta recusa.

### O que foi conferido
- **Recusa sem linha protegida:** os 19 casos do teste novo e mais 7 grafias minhas (dois argumentos do `printf`, continuação de linha, subshell, `perl -i`, caminho com `..`, cópia de heredoc, heredoc do `bash`) recusam com a mensagem que aponta o `forge-check anotar`.
- **O que segue livre:** ler com `grep`, `awk`, `sed -n`, `diff` e `git log`; copiar o pedido para fora; anotar pela ferramenta, também dentro de `bash -c` e com a saída num log; gravar relatório por heredoc que cita a frase e o pedido.
- **Recusa a mais, declarada no PR:** programa que cita o pedido, grava noutro arquivo e traz a frase na mesma chamada (reproduzido). Há saída simples: gravar pelo Write ou separar as chamadas.
- **Tempo do hook:** 12 chamadas alternadas por caso, base e head, medianas da segunda rodada em ms: ler 289 e 298; escrever 300 e 301; relatório de 500 linhas 317 e 348. Na primeira rodada, ler e relatório saíram mais rápidos no head: a diferença é ruído da máquina.
- **Guardas:** 9 mutantes, um por operando da condição nova; a mutação do diff passou no CI.
- **Testes:** `python3 -m unittest tests.test_decisao_pelo_bash tests.test_historico_sem_remover_selo`: 10 testes, OK.
- **Tamanho:** 17 linhas acrescentadas no hook, um comportamento só.

### Sobre o limite declarado (A1)
Cabe noutro corte. Antes deste PR toda escrita da frase num pedido sem linha protegida passava, então o limite não piora nada. A forma exige partir a frase de propósito, com escape dentro de texto aninhado. Fechá-la pede levar a leitura da frase para cada nível da conferência, mudança maior que a deste item.
