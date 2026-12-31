---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-folga-dos-tetos
commit: af84483806dbc3bb9879db18248e3d8074f48b23
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o brief diz a folga dos tetos e confere o Bash do destino (E900.1291, PR 2031)

## Parecer
**Aprovado.** O brief gerado diz quantos caracteres cabem em cada arquivo com teto que a etapa cita, e a etapa de parecer, PR ou merge a papel sem Bash é recusada. Um achado recomendado, que não devolve.

afrouxamento real: não. A geração do brief só ganha uma recusa. O risco é a isenta esconder uma condição perdida, e ele não se confirma: a condição segue no mesmo lugar e o M13 a prova.

- ci: af84483806dbc3bb9879db18248e3d8074f48b23 verde

Run 52844978434. Na 1.ª tentativa, a parte 7/10 caiu com "processo 2 morto pelo sinal 9": 344 testes não rodaram e a anotação não cita teste reprovado. Na 2.ª tentativa, no mesmo commit, a parte passou. As duas specs de mutação do diff estão verdes. Esperam só o parecer e o rótulo.

### A condição isenta é a mesma?
Sim. `if destino_sem_bash(destino)` virou `if sem_bash`, no mesmo lugar e com o mesmo filtro das provas. `sem_bash` recebe essa mesma chamada poucas linhas antes, e `destino` não muda no caminho. O M5 da spec antiga e o M13 da nova trocam essa condição por `False`, e a mutação do CI passou nas duas specs.

O bloco das formas de commit virou `elif`. Só muda para o papel sem Bash, que não teria como usá-las.

### Teto de condições e junção com a develop
Contagem com as funções do próprio `bin/forge-mutante`, operandos somados, limite de 5000:

| Commit | Condições |
|---|---|
| base 01d3db6d1 | 4966 |
| este head | 4968 |
| develop 6405e8434 | 4967 |
| junção dos dois | 4969 |

A combinação é segura sem trazer a base. O merge local em pasta descartável saiu sem conflito. Nela, `--cobertura` contra a develop saiu com 0, `--conferir` achou todos os trechos no lugar, e 106 testes dos quatro módulos afetados passaram (1 pulado). A folga lê com `git show`, que a mudança da develop não altera: esse comando continua fora da leitura da config.

O corpo do PR diz 4966 para o head. Esse é o número da base; o certo é 4968. Corrigir o corpo não muda o commit.

### O cartão fecha?
Sim. O que faltava no BRIEF-SEM-PR-PROVA-PENDENTE era conferir o `tools:` do destino, mostrar a folga dos tetos e medir o comando que o `brief selar` imprime. Os três estão aqui, o último como teste que roda o comando como ele sai. As provas pendentes até o PR já estavam na base.

### O que foi executado neste head
- `tests.test_folga_dos_tetos` e `tests.test_brief_gerar_sem_bash`: 16 testes, OK.
- `brief gerar` com o pedido real, etapa `review` a `forge:software-architect`: recusado, com o motivo e o que fazer. Etapa `codigo` ao mesmo papel: gerado, com a linha de quem roda os comandos, só a prova de arquivo e sem as formas de commit.
- Folga no Base-sha contra a conta direta: `agents/tech-lead.md` cabem 3, `agents/jarvis.md` cabem 86 (vale o teto mais apertado dos dois) e `skills/engineering-practices/SKILL.md` cabem 3. Os três batem.
- Briefs gravados para os dois papéis sem Bash: nenhum tem etapa que a recusa alcance.

### Sobre o A1
O caso pede um projeto com um arquivo de mesmo nome e outro formato. No Forge, o teste com as fontes de verdade guarda a forma. Correção mínima: ignorar a entrada que não tem o número esperado.

## Achados
- A1 (recomendado) bin/forge_tamanho.py:224 · reproduzido: fonte de tetos com JSON válido em outra forma derruba a folga (`[]` dá AttributeError, `{"a.md": 10}` dá TypeError, `{"a.md": {}}` dá KeyError), e o `brief gerar` cairia junto; ausente ou inválida, ela já sai vazia
