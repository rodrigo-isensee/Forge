---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-so-cd
commit: 925e06d640953f3f00b32b72b3acc094193e9aea
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.2056 (PR 2130)

Aprovado, sem achado. A mudança só acrescenta uma recusa ao selo do brief, e o tempo da expressão nova cresce em linha reta com o tamanho da entrada.

Gatilhos: caminho protegido da catraca (`bin/forge-check`).

- ci: 925e06d640953f3f00b32b72b3acc094193e9aea verde

afrouxamento real: não. O diff não remove nenhuma linha: entra uma recusa em `conferir_pq` (`bin/forge-check:9773`), e as que existiam seguem iguais, na mesma ordem.

## Achados

## Sondas

## O que foi lido
O diff inteiro contra a base `7bb3371c960df01230d5a6a482fb607c865133f5`: quatro arquivos, 102 linhas a mais e nenhuma a menos. O `conferir_pq` tem um chamador só, a conferência do brief (`bin/forge-check:11130`).

## Tempo da expressão
A expressão (`bin/forge-check:9711`) não tem trecho ambíguo: cada `cd` vai até o separador seguinte, e o trecho do meio não aceita separador. Por isso o retrocesso não se multiplica.

- **Formas hostis:** 13, com muitos `cd`, separadores, espaços e quebras de linha seguidos, de mil a cem mil repetições. Mais 7203 entradas: todas as sequências de 4 fichas entre 7, repetidas, com 3 finais diferentes.
- **Pior tempo medido:** 112 ms, numa entrada de 1,28 milhão de caracteres. A mesma forma leva 0,5 ms com 20 mil, 2,1 ms com 80 mil e 9 ms com 320 mil.
- **No uso:** o teto do brief é de 10 mil caracteres, tamanho em que o tempo fica abaixo de 1 ms.
- **Carga do módulo pelos hooks:** a expressão é texto e só compila no uso; a carga não ganha compilação.

## Recusa indevida
- Nos briefs já gravados (18102 arquivos, 28916 linhas de prova de comando), a regra nova não recusa nenhuma.
- A troca de pasta com substituição de comando dentro do caminho também é recusada. É o lado seguro: a mensagem ensina a forma aceita, com o comando depois do `cd`.

## Provas
- Os 4 testes novos da classe `ProvaSoDeCd` (`tests/test_brief_prova_possivel.py`): `OK` na cópia de revisão.
- Mutação, lida no registro do CI: os 5 mutantes de `tests/mutantes/v052-brief-prova-so-cd.json` morreram.
- Suíte: verde no CI do commit revisado. Faltam só os status que esperam o parecer e o rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, medição local da expressão e os testes novos. Suíte e mutação só no CI.
