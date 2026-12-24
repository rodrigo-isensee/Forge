---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-area-credencial-em-todo-arquivo
commit: 4248819eb867f165e8a23ecdc151d5d6b623de3b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, E900.49 (PR 1739)

## Achados
- A1 (bloqueante) tests/mutantes/v052-area-credencial-em-todo-arquivo-2.json:22 · a mutação desta spec está vermelha no CI: tirar o `strip` do nome não muda o aviso do teste declarado, porque `caminho_impresso` já limpa o `\t` do fim. A parte das aspas, que o `strip` de fato resolve, não tem teste.
- A2 (recomendado) bin/forge-check:7515 · a busca roda antes do limite de 5 MiB e agora lê também o binário inteiro: 60 MiB levaram 16 s e 558 MiB de pico no ensaio, para um arquivo que seria recusado de todo modo. Confira tipo e tamanho antes de ler o conteúdo.

## Sondas
- S1 · nome `docs/ação nova.md` no cabeçalho, com e sem o `strip` de bin/forge-check:7473 · espera: avisos diferentes · obtido: `docs/ação nova.md` nos dois
- S2 · nome com aspas no cabeçalho, com e sem o `strip` de bin/forge-check:7473 · espera: avisos diferentes · obtido: diferentes; sem o `strip` sobram a aspa e o `b/`, e nenhum teste usa esse nome

## Parecer
Reprovado só pelo A1. O comportamento do código está certo; falta a prova de uma guarda, e o job de mutação, exigido para o merge, reprova.

**A1, conserto.** Teste com nome que o git põe entre aspas (o aviso traz o nome sem a aspa de fora e sem o `b/`), e o mutante do `strip` apontando para ele. O comentário de bin/forge-check:7473 atribui o `strip` só ao `\t`: ajuste-o para citar as aspas. O sobrevivente foi identificado por leitura e pelas sondas S1 e S2; o log do CI não foi lido e os mutantes não foram rodados aqui.

**Leitura por estado.** Acerta. Em repositório de brinquedo, com todos os casos no mesmo preparado, o nome e a linha saíram certos em: arquivo novo (com e sem `\n` no fim), vazio, renomeado com mudança, renomeado puro, apagado, só mudança de modo, modo com conteúdo, dois trechos no mesmo arquivo e conteúdo que imita cabeçalho. O arquivo sem trecho não deixa estado para o seguinte, porque cada `diff --git` reabre o cabeçalho.

**Guardas conferidas à mão.** A falha do git (7464), a reabertura do cabeçalho (7468), o ramo do cabeçalho (7472), a recusa na leitura que falha (7515) e o aviso dela (7518) têm mutante e teste do ramo. O fim do cabeçalho no `@@` (7471) não tem mutante próprio, mas sem ele nenhuma credencial seria acusada e os testes novos falhariam.

**Isenção da condição antiga.** Verdadeira: `l.startswith("+++ b/")` saiu do código e o papel dela passou ao ramo do cabeçalho, com mutantes próprios na primeira spec.

**Mudanças além da receita.** Cabem no mesmo comportamento: ler em bytes, não citar o nome acentuado e recusar na falha servem à mesma busca e ao mesmo aviso. Quem mais chama `_git_da_area` lê saída do git em linhas e não muda. O tamanho está dentro do teto (H1).

**Afrouxamento real: não.** A busca passa a ler mais conteúdo e a falha de leitura, que valia por busca sem achado, passa a recusar. Nada que era recusado passa a ser aceito.

**Testes.** `python3 -m unittest tests.test_area_git_neutro`: 15 verdes nesta cópia. `forge-mutante --cobertura` e `--conferir` contra a base: rc 0, sem condição descoberta e com todos os trechos no lugar.

**CI.** No commit revisado, `mutação (specs do diff)` da segunda spec está vermelha; as dez partes da suíte e a primeira spec estão verdes. Por isso não há linha de CI verde.
