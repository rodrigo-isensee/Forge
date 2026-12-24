---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pareceres-envio-unico
commit: f85e8acfb793faaafdcaab5f5af4c666e15386ae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, PR 1732 (revalidação da E900.27, parecer da E900.34)

## Achados
- A4 (recomendado) bin/forge-enviar-pareceres:96 · Com um `cherry-pick` já em curso na raiz e o índice limpo, a junção é recusada e o `--abort` encerra a operação que já estava lá (S2). Recuse também a raiz com operação do git em curso, junto da linha 90, com teste.

## Sondas
- S1 · três cópias válidas; na raiz, arquivo versionado apagado, renomeado ou com o modo mudado, só no índice · espera: recusa antes da junção, com o `git status` igual · obtido: rc=1, 0 envios e `git status` igual nos três casos
- S2 · três cópias válidas; na raiz, sequência de `cherry-pick` parada com o índice limpo · espera: recusa com a sequência intacta · obtido: rc=1, 0 envios, branch no mesmo head, mas a sequência em curso foi encerrada

## Parecer
Aprovado. Delta lido: `8e3eb740d..f85e8acfb`, no domínio do review (comando, receita, changelog, mutantes e testes).

afrouxamento real: não. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam. O delta só soma recusas (índice, tipo repetido, nome do documento) e estreita o envio à branch. O comando segue sem publicar, gravar status ou decidir aprovação, e o envio passa pelo pre-push.

### Os recomendados do review anterior
- **A2, tipo repetido: fechado.** A linha 78 compara o número de tipos com o de cópias e recusa, sem enviar nada. Tem teste e mutante declarado.
- **A3, sha na receita: fechado.** A receita diz que o sha do commit na cópia do revisor não serve para o `parecer conferido`, e por quê. Um teste guarda a frase.
- **A1, texto dos agentes:** fora deste item, por decisão de quem conduz o pedido. Não bloqueia.

### A recusa da raiz com mudança no índice
**Está certa.** `diff-index --cached` compara o índice com o HEAD, que é o que o `--abort` apagaria. Pega arquivo novo, mudado e anunciado (`add -N`), nos testes, e apagado, renomeado e com modo mudado, na S1. Se o git não consegue ler o índice, também recusa. A saída que a mensagem ensina, `git restore --staged`, mantém o arquivo na pasta.

**Está na ordem certa.** Fica depois das conferências, que não mexem no índice nem nos arquivos (só trazem objetos), e logo antes do `cherry-pick`, a primeira escrita. Sem nada entre as duas, a janela para o índice mudar é a menor possível.

**Não recusar a mudança fora do índice é correto.** O desfazer a preserva, e o teste cobre a junção que para no meio e a que envia.

O que sobra é a operação já em curso (A4). Não bloqueia: na S2 nenhum arquivo nem commit se perdeu, a branch ficou no mesmo head, e a raiz é a cópia de quem fecha a rodada, onde o caso é raro.

### As perguntas do brief
- **O arquivo novo é o caminho certo?** Sim, como na rodada anterior. O hook não deixa rodar `bin/forge_pareceres.py` como programa, e o `forge-check` confere, não envia. O comando reusa o módulo sem copiar regra. Tem 125 linhas, dentro do teto, e um comportamento só.
- **A receita bate com o comando, incluídos os shas?** Sim. O `--ff` mantém o sha do primeiro commit e troca o dos seguintes; o comando imprime os shas lidos depois da junção, e a receita manda citar esses. O nome do documento aceito é o do pedido ou o da branch.

### O que conferi
- Rodei `tests/test_pareceres_envio_unico.py`: 23 testes, todos verdes, e as duas sondas acima, em repositório local com `gh` falso.
- Mutação: não rodei aqui; os três jobs das specs do diff estão verdes no CI.
- Não verificado: o uso num PR real.

- ci: f85e8acfb793faaafdcaab5f5af4c666e15386ae verde
