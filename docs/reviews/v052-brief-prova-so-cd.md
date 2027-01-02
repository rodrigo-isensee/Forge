---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-so-cd
commit: 925e06d640953f3f00b32b72b3acc094193e9aea
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 · o selo recusa a prova que é só `cd` (PR 2130)

## Achados

- A1 (recomendado) bin/forge-check:9773 · reproduzido: sem crase, a frase `cd bin e rode make` é recusada com "é só `cd`", o que não descreve a linha. A correção ensinada serve. Sugestão: na prova sem crase, dizer também que o comando vai entre crases.

## Parecer

Aprovado. A prova `cmd` em que todo comando é `cd` reprova no selo, e nada mais muda.

**Tempo com linha longa ou hostil.** Medi dez formas de entrada, com 20 mil e 40 mil repetições (até 160 mil caracteres): `cd;` repetido, com e sem final que não casa, espaços, separadores e `cd` em série. A expressão levou no máximo 0,013 s, e a conferência inteira da linha, 0,37 s. O tempo cresce em proporção ao tamanho: cada volta do grupo começa por `cd` e termina num separador, sem duas leituras possíveis do mesmo trecho.

**Prova útil que começa por `cd`.** Rodei 33 formas, além das do teste do PR. Seguem aceitas as que trazem outro comando na mesma prova: com `&&`, `;`, `&`, `||` ou `|`, com subshell, chaves ou `!`, com vários `cd` antes do comando, com separador dentro de aspas e com nome que só começa por `cd`. Três recusas merecem nota:

- `cd bin` e `make` em crases separadas: recusa certa. A entrega só lê a primeira crase, e o comando útil ficaria de fora.
- `cd $(make build)`: recusa certa. O código de saída é o do `cd`, não o do comando de dentro.
- Frase sem crase que começa por `cd`: não é comando, e a entrega não a lia. Fica a mensagem (A1).

Nos 18103 briefs gravados, com 70811 linhas de prova, a regra nova não recusa nenhuma.

**Mensagem.** Diz a forma certa, `cd <pasta> && <comando>`, com o número da prova e a regra.

**Brief já selado.** Segue valendo: a recusa está em `conferir_pq`, chamada só por `conferir_brief`. A entrega usa `conferir_provas`, que o PR não toca.

**Testes.** Rodei o módulo tocado: 18 testes, todos verdes. No registro do CI deste PR, os mutantes CD-M1 a CD-M5 morreram; cobrem a recusa, a prova sem crase, o comando junto, o nome parecido e os `cd` em série. Não rodei a suíte completa nem mutação.

**Tamanho e forma.** Quatro linhas de código, um comportamento só, fragmento do changelog presente. A árvore do commit de merge é igual à que o `git merge-tree` dá para os dois pais.

afrouxamento real: não. O PR só acrescenta uma recusa; nenhuma outra sai, e nenhum teste foi apagado ou mudado.

- ci: 925e06d640953f3f00b32b72b3acc094193e9aea verde
