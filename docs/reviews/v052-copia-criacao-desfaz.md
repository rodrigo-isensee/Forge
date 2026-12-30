---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: f92448a1b3702a8e2f3b6e230c7290e0af70d17c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1135 (PR 2010)

Diff lido inteiro, de `bb8a7215926e2070d6f4b3370e4ad6e80c72cf51` a `f92448a1b3702a8e2f3b6e230c7290e0af70d17c`: 15 arquivos.

## Achados
- A1 (bloqueante) bin/forge-copia:394 · o registro que outro processo cria no mesmo destino depois da `foto` conta como desta chamada: `desfazer` apaga o registro e, se a pasta já estava travada, também os arquivos do outro. Reproduzido em 4 sondas; na base, as 3 repetidas não apagam nada.
- A2 (bloqueante) bin/forge-copia:385 · com a entrada padrão fechada, o fd da pasta é 0 e `if self.fd` o lê como falta: `clone` sai 2 e `worktree` sai 1, culpam outro processo que não existe e deixam a pasta criada. Reproduzido; na base, os dois saem 0.
- A3 (recomendado) bin/forge-copia:379 · destino com pastas intermediárias que não existiam: o `makedirs` as cria, e a parada tira só a última. As de cima ficam, vazias, e o aviso diz que apagou o que criou.

## Sondas
- S1 · `worktree` A espera antes do `update-ref`; `worktree` B termina no mesmo destino; A segue · espera: A recusa e B fica inteira · obtido: A sai 1, o registro de B some e o `git status` em B sai 128
- S2 · a mesma espera, com SIGTERM em A · espera: A desfaz só o dela · obtido: A sai pelo SIGTERM, o registro de B some e o `git status` em B sai 128
- S3 · a mesma espera, com B feita por `git worktree add` · espera: A recusa e B fica inteira · obtido: A sai 1, o registro de B some e o `git status` em B sai 128
- S4 · A travou a pasta vazia e espera antes do `git worktree add`; B entra por `git worktree add` e grava um arquivo novo; A segue · espera: A falha e B fica inteira · obtido: A sai 1; a pasta de B, com o arquivo novo, e o registro dela somem
- S5 · `clone` e `worktree` com a entrada padrão fechada, destino livre · espera: saída 0 · obtido: saída 2 e 1, com `outro processo ocupou`, e a pasta fica

## Parecer
Reprovado por A1 e A2. O caminho comum está certo: a parada em cada ponto desfaz o que a chamada criou, e os 27 testes do PR passam. O que falha é a prova de autoria do registro da worktree.

afrouxamento real: não. Nenhuma recusa ou conferência existente ficou mais fraca, há uma recusa nova (destino ocupado por outra criação) e a lista de legado diminuiu. A1 é defeito do código novo, não controle afrouxado.

**A1, a causa.** `registros()` aceita todo registro que aponta para o destino e não estava na `foto`. Isso prova que ele é novo, não que é desta chamada. O PR promete que a segunda criação não apaga nada da primeira, e o critério de reversão dele é justamente apagar algo que a chamada não criou.
- S1 a S3: a janela vai da `foto` até a trava da pasta e inclui o `update-ref`, que fica mais lento com a máquina carregada ou com hook de referência.
- S4: a trava só vale entre duas chamadas do `forge-copia`; o `git worktree add` puro não a olha. Aqui se perde arquivo que nenhum commit tem.
- Os testes atuais não pegam: o de duas criações roda sem registro nenhum, e o do destino travado também.
- Caminho sugerido: só aceitar o registro cujo `HEAD` aponta para a branch que esta chamada criou, e nenhum quando a pasta não foi aberta por ela. O teste repete S1 e S4.

**A2, a correção.** Comparar com `None` em `abrir` e em `desfazer` (linhas 385 e 413), com um teste de entrada fechada.

**O que já existia antes da chamada.** Fica, nos caminhos que li e nos testes: a pasta vazia, o link, a branch, o registro antigo do mesmo caminho e o da vizinha. A1 atinge o que outro cria durante a chamada.

**Os cinco ids fora do legado.** Conferido. A segunda spec do `stack-deps` tinha 12 mutantes e segue com 12, com as mesmas guardas e os mesmos testes; oito ganharam id novo. Os cinco que saíram da lista só se repetiam entre ela e a primeira spec. Os cinco que ficaram ainda se repetem entre a primeira e a terceira. Nas outras seis specs antigas, contagem, guardas e testes são iguais, e só o trecho procurado acompanha o código.

**Develop de hoje.** Trazer `3d13a07b73f4eca0f5899fcd822eb060df64d066` não dá conflito, e as linhas somadas e tiradas são as mesmas. O `git patch-id --stable` muda, por uma linha de contexto em `tests/test_testes_tocados.py`.

**Provas**
- `python3 -m unittest -q tests.test_copia_criacao_desfaz`: 27 testes, OK.
- Sondas em pasta temporária. S1, S2, S3 e S5 rodaram também com o `bin/` da base; S4, só neste head: na base, o caminho da worktree não apaga pasta.
- CI deste head: suíte, instalação, mutação das specs do diff e catraca verdes; pendente só a bateria, que espera o parecer.
- Não rodado aqui: a suíte e a mutação (máquina carregada); valem as do CI.

- ci: f92448a1b3702a8e2f3b6e230c7290e0af70d17c verde
