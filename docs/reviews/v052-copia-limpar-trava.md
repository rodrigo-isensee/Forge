---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-trava
commit: 1711e3efc7ce13009024f966d17e35483941c760
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.775 (PR 1952)

## Parecer
Aprovado, sem achados. O `limpar` e a limpeza geral não mexem mais na mesma cópia ao mesmo tempo, e a sobra de uma cópia aninhada fica no `.lixo/` que o `varrer` lê.

## A trava
- **Quando é pega:** depois da primeira conferência e antes de qualquer troca de nome ou remoção. O `apagar` confere a cópia de novo já com a trava, então o que mudou entre as duas não passa. Antes dela só há o que já havia: a leitura e o fetch do PR mesclado dentro da cópia.
- **Quando é solta:** o `finally` do `limpar` cobre sucesso, recusa, erro e interrupção pelo teclado. Morto o processo, o sistema a solta; o descritor não passa aos comandos filhos, e um git órfão não a segura.
- **Ninguém trava a si mesmo:** o `varrer` e o `deps --selar` não chamam o `limpar`; o `varrer` usa o `avaliar`, que não pega a trava. O `forge-fechar` chama o `limpar` em dois pontos e não segura esta trava.
- **Dois `limpar` juntos:** a trava dividida os deixa correr. Sonda com duas cópias de mesmo nome, em pastas diferentes e no mesmo segundo: uma sai, a outra fica inteira no lugar com saída 1.

## A trava que ainda não existe
Aceitável; não para a entrega.
- **Ensaiado aqui, com a pasta de estado só de leitura e sem o arquivo:** o `limpar` sai 2, com a cópia intacta, o motivo e o que fazer. O `forge-fechar`, no ambiente de teste dele, mescla, apaga a branch remota, deixa a worktree e a branch local e termina com código 3, com os comandos pendentes impressos. Isso cobre o que o PR dizia ter só lido no código.
- **Por que aceitar:** nada se perde, o merge vale, e a recusa acontece só até a primeira limpeza fora do sandbox, que cria o arquivo. Seguir sem trava devolveria a corrida que o item corrige.
- **Com o arquivo já criado:** abrir com as mesmas opções e travar um arquivo existente em montagem só de leitura funcionou no sandbox desta sessão.

## Guardas anteriores
Nenhuma saiu.
- **`pelo_lixo`:** seguem a pasta ou o `.lixo` que é link, a conferência de dispositivo e inode, a nova conferência depois da troca de nome e a marca antes da remoção. A pasta de origem continua aberta sem seguir link; se não abre, o erro vira saída 1, com a cópia no lugar.
- **Specs mudadas:** em `v049-copia-limpar-worktree`, a guarda do `.lixo` que não abre sem seguir link, e em `v049-copia-varrer-seco-3`, a da pasta das cópias no projeto, mudam só o texto procurado e o trocado; guarda e teste declarado são os mesmos. As três specs do diff estão verdes no CI.
- **`tests/test_forge_copia.py`:** muda só o ambiente, para nunca usar a trava da máquina; as asserções são as mesmas.

## Provas
- **Vermelho antes:** o módulo novo sobre o `bin/forge-copia` da base-sha ec310651ee0971145502711511a7781c49158944 falha em 5 dos 7 testes. Os outros dois guardam o que a mudança poderia quebrar: o `limpar` no sandbox e a volta da cópia aninhada à pasta dela.
- **No head:** `test_copia_limpar_trava` 7 e `test_forge_copia` 178, todos OK. A suíte e a mutação são as do CI.

## Limites declarados no PR, aceitos
- A cópia aninhada interrompida antes da nova conferência volta a `wt/<nome>`, não à pasta de dentro. Antes ela ficava esquecida em `wt/grupo/.lixo/`.
- Uma consulta demorada ao `gh` com a trava na mão adia a limpeza geral, que recusa e passa na vez seguinte.

afrouxamento real: não. Nenhuma recusa saiu; o `limpar` ganhou duas (trava ocupada e trava que não abre), e a limpeza geral pode ser adiada, nunca liberada, por um `limpar` em curso.

- ci: 1711e3efc7ce13009024f966d17e35483941c760 verde
