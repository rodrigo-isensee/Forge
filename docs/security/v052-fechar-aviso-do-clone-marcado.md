---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-aviso-do-clone-marcado
commit: 9742c55ef0069d7e729c8f0a6746a5b603123cdd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, aviso do clone que fica por marca no índice (E900.271, PR 1773)

**Veredito:** aprovado, sem achado. **Afrouxamento real: não.** O diff de `bin/forge-fechar` muda só o texto do aviso e do comando pendente; a decisão de apagar ou guardar o clone é a mesma da develop.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

## Achados

## Sondas

## O que foi conferido
Sondas em repositórios temporários, no head e na base `1fe388be065f900c859b9ca8a7937c5c884582fb`.

1. **Recusas de apagar: nenhuma saiu nem enfraqueceu.** `preso_na_copia` e a condição que antecede o `rm` (`bin/forge-fechar:1086`) não mudaram, e `indice_sem_marca` segue devolvendo 1 na recusa (`:1040`). Em 15 clones (limpo, com cada marca, marca sem mudança, mudança, arquivo novo, stash, commit não enviado, worktree ligada, submódulo, índice ilegível, outro origin e marca somada a commit, stash ou arquivo novo), head e base decidem igual: só o limpo sai.
2. **Escape da pasta: certo.** O aviso (`:1039`) e o comando pendente (`:1091`) usam `printf '%q'`. Em 19 nomes de pasta (espaço, aspas simples e duplas, crase, cifrão, quebra de linha, tabulação, caractere de controle, ponto e vírgula, barra vertical, redirecionamento, curinga, entre outros), cada comando saiu em uma linha só; executados, os 19 do bloco pendente e os 19 do aviso mostraram a marca e nenhum nome virou comando.
3. **O comando copiado só lê.** `ls-files -v` não muda o clone: o índice ficou idêntico depois da execução. Ele não aciona nada além do que o `status` sugerido na develop já acionava, medido com programas de isca na config do clone. Durante o próprio `--limpar`, nenhuma isca foi acionada.
4. **Motivo por clone.** `marcado` é local e volta a 0 em cada clone (`:1061` e `:1084`), então o motivo de um não passa ao seguinte nem vem do ambiente. Na limpeza dos antigos, que usa a mesma conferência, ele não é lido.

**Limite conhecido, sem risco de segurança:** o clone com marca e também com commit não enviado recebe só o comando da marca. O aviso geral, que cita commit não enviado e stash, continua a sair, e um novo `--limpar` confere tudo de novo antes de apagar.

## CI e mutação
No head `9742c55ef0069d7e729c8f0a6746a5b603123cdd`: a suíte (10 partes), a instalação, a catraca e a mutação da spec do diff passaram. Aqui rodou só `tests/test_fechar_limpar_clone.py`: 36 testes, todos verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; a suíte e a mutação não rodaram aqui.
