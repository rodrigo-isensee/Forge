---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-hora-da-trava
commit: b12c5699e701443fa8096672e61dd3d5001d435a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 (E900.1490), trava com pid ou hora de zero à esquerda (PR 2053)

Lido: o diff inteiro contra a `develop` (`301471d1734672398048f218fa48d15c0a245672`), 1 commit e 6 arquivos, a função `travar_pr` toda, quem grava a trava e o começo do script, onde o locale é fixado.

## Sondas
- S1 · o módulo de teste novo com o `bin/forge-fechar` da base · espera: falha em todo caso de zero à esquerda · obtido: 7 falhas (hora 09, 0100, a de agora com um zero antes e 0; pid 01, 09 e 0); a trava normal passa
- S2 · trava `mesclado` com zero antes da hora, sem e com `--limpar` · espera: para com 4, trava intacta, nenhuma chamada ao gh · obtido: isso nos dois casos
- S3 · trava `mesclado` sem zero à esquerda, de 60 s e de 90000 s · espera: a recente prende, a vencida é liberada · obtido: 4 com a trava intacta; 0 com a trava liberada
- S4 · `[0-9]` e `[1-9]` do bash contra 1112061 caracteres Unicode, com `LC_COLLATE=C`, em C, en_US e pt_BR (UTF-8) · espera: só os ASCII · obtido: 10 e 9 nos três; sem o `LC_COLLATE=C`, 1050 e 977 em en_US e pt_BR
- S5 · cada uma das três trocas declaradas equivalentes, com os testes dela · espera: passam com o `LC_COLLATE=C` do script e falham sem ele · obtido: isso nas três

## Parecer
**Aprovado**, sem achados. O conserto é de uma linha, resolve a causa e só aperta.

afrouxamento real: não. A expressão nova aceita menos do que a antiga: tudo o que ela aceita, a antiga aceitava. Os três mutantes que viraram equivalentes não tiram cobertura, como mostro abaixo.

- ci: b12c5699e701443fa8096672e61dd3d5001d435a verde

### O que a mudança faz
| Trava encontrada | Antes | Agora |
|---|---|---|
| hora `0100` ou outra com zero à esquerda | lida em octal; parecia vencida e era liberada | para com 4, trava intacta |
| hora `09` | a conta da idade quebrava | para com 4, trava intacta |
| hora ou pid `0` | aceitos | para com 4, trava intacta |
| pid `01`, com hora vencida | liberada | para com 4, trava intacta |
| normal, vencida e mesclada | prende, libera, prende | igual |

O próprio script nunca grava número assim: o pid vem do `$$` e a hora, do `date +%s`. Por isso a regra nova não prende uma trava legítima. Zero no meio ou no fim continua valendo, e há teste e mutante para isso.

### Os três equivalentes de `tests/mutantes/v049-fechar-faixas-locale.json`
São equivalentes de verdade, não cobertura perdida:
- O script fixa `LC_COLLATE=C` na linha 161, depois de desfazer o `LC_ALL`. As três linhas mudadas pelos mutantes vêm depois (312, 473 e 2887), e nada no meio troca o locale.
- Com ele, `[0-9]` e a lista `[0123456789]` aceitam exatamente os mesmos caracteres (S4).
- Os testes continuam declarados, e a ferramenta os roda. Se alguém tirar o `LC_COLLATE=C`, os três deixam de ser equivalentes, os testes falham (S5) e a spec é recusada. Essa linha tem ainda mutante próprio em `tests/mutantes/v052-fechar-ensaio-igual.json`.

### A mensagem para quem encontra a trava
Diz o que fazer: mostra o conteúdo lido, avisa que nada foi enviado, mesclado nem limpo, e termina com "confira e apague-a:" e o comando `rm` com o caminho completo. É a mesma dos outros casos ilegíveis, e o teste novo exige o caminho nela. Com `--limpar` a parada é igual, então a pessoa apaga a trava e repete o comando.

### Testes e CI
- CI do head concluído e verde: as 10 partes, a instalação, a catraca e as 3 specs de mutação. Falta só o que espera este parecer.
- Aqui rodei o módulo novo (3 testes, OK), os testes de `TravaPorPr` (OK) e as sondas, tudo com repositório, `gh` e pasta de trava descartáveis. Nenhuma trava real foi tocada.
