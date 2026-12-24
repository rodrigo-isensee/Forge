---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3645, volta 5)

## Achados
- A5 (recomendado) bin/forge_pareceres.py:434 · segue aberto: o motivo do `fetch` se perde, e a Recusa diz só que o commit falta depois dele. O corpo do PR o deixa para fatia própria

## Parecer
**Aprovado.** O A9 está fechado: o `--config-env` é montado em bytes, do que o git devolveu até o argumento, sem decodificar. O resultado não depende mais da codificação do sistema.

**Afrouxamento real: não.** O delta não tira guarda, `tests/config.json` não mudou e nenhum teste saiu. Os testes que passaram a comparar em bytes cobram o mesmo.

## Revalidação
Delta lido, pelo `forge-check parecer delta`: `0a20ad882d541d11ae83aec133be30653bfb0ff9..5ef35c1fddc3a07a9d6923d910a9258eb513fe55`.

| Pergunta do pedido | Resposta |
|---|---|
| O A9 está fechado, com o argumento em bytes? | Sim. O `split`, o prefixo, o sufixo e a comparação com `alias.` são todos em bytes |
| Os testes em bytes cobram o mesmo que antes? | Sim. A comparação segue sendo do dicionário inteiro, nome e valor; só o tipo da chave mudou |
| Algo além disso mudou no código? | Não: são as duas linhas da lista `zerados` |

### O que foi conferido
- Sonda com o `git_lido` real e 32.512 nomes de apelido de dois bytes (o primeiro de 0x80 a 0xFF), em Big5, Latin-1, EUC-JP e UTF-8. O código anterior trocava 4 nomes em Big5; o novo não troca nenhum nas quatro, e nenhuma leitura falhou.
- O apoio `em_codificacao` generaliza o `em_latin1`: em ISO-8859-1 o mapa de caracteres é o mesmo de antes, e a codificação do processo filho segue conferida.
- O teste novo confere antes que a ida e volta em Big5 troca os bytes do nome escolhido, então não passa em vazio.
- Mutantes: dos três ajustados, dois fazem a mesma troca na linha nova, e o da leitura em UTF-8 fixo reproduz o mesmo defeito por outro trecho. O novo restaura a ida e volta pela codificação do sistema.
- As classes `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros`: 40 testes verdes, com o git 2.53.0 e o Python 3.14.4.
- CI do head (run 51490523835): suíte (10 partes), instalação e mutação verdes. No log, os 41 mutantes das quatro specs morreram.

### O que não foi conferido
- O gancho da config não foi executado aqui: o git local é o 2.53.0.
- A queda do teste novo antes do conserto é relato do autor; o mutante que restaura a leitura anterior morre no CI.
- O `catraca` vermelho é da rodada 51490523795; na 51490545688 a conferência está verde e falta o rótulo do dono.

- ci: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55 verde
