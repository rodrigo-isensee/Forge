---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-corrida
commit: aaaa266afb3df627f79b716737cd887124632d15
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.740 (PR 1949)

## Parecer
Aprovado, sem achados. O que alguém escreve no clone entre a última conferência e a troca de nome não se perde mais: a cópia volta ao nome, o `limpar` sai 1 e diz o motivo.

## O caminho comum guarda as mesmas recusas
O `pelo_lixo` saiu do `tirar_worktree` e atende também o clone. Comparado com a base, recusa por recusa:

| Recusa | Worktree | Clone |
|---|---|---|
| administração que não aponta para ela, ou travada | segue no `tirar_worktree`, antes da troca de nome | não se aplica |
| pasta das cópias ou `.lixo` que é link | igual | nova |
| pasta movida que não é a conferida (dispositivo e inode) | igual | nova |
| config fora da lista, branch trocada, sujeira, depois da troca de nome | igual | nova, e o commit fora da origem também conta |
| origin de outro repositório, antes e depois da troca de nome | nova | nova na cópia em branch; na destacada, já havia a de antes |

- **Administração da worktree:** só sai se a pasta saiu. Com recusa ou erro na remoção, ela fica, como na base.
- **Origin na cópia destacada:** a conferência saiu do `fora_do_fechamento`, mas o `avaliar` a faz logo depois, para toda cópia e antes de qualquer remoção. Muda só qual motivo aparece primeiro.
- **`varrer`:** o `remover` não mudou. O `--entregues` retorna antes da conferência nova, e nos outros modos ela só acrescenta recusa.
- **Remoção que falha:** a pasta já conferida fica no `.lixo/` com a marca, e a mensagem diz onde.

## Provas
- **Vermelho antes:** o módulo novo, rodado sobre o código da base-sha 3d2de63173ae840e8ab0d4c57adb44b810a2b003, falha em 7 dos 9 testes; na base, o arquivo e o commit escritos na janela somem com saída 0. No head, os 9 passam.
- **Sondas próprias na mesma janela, em cópias fictícias:** arquivo ignorado, stash e commit em outra branch com volta à original devolvem a cópia ao nome; a pasta trocada por outra não é apagada, nem a original.
- **Testes locais no head:** `test_copia_limpar_corrida` 9, `test_forge_copia` 178, `test_forge_copia_varrer` 135, todos OK. A suíte e a mutação são as do CI.

## Os testes mudados seguem provando o mesmo
- **Escrita durante a consulta ao gh:** só passa a rodar na pasta da origem fictícia, que o `limpar` agora lê; as asserções são as mesmas.
- **Remoção que falha:** segue exigindo saída 1 e a mensagem. A pasta intacta no nome virou a pasta inteira no `.lixo/`, com a marca e o lugar dito.
- **Clone com worktree ligada:** ficou mais estrito, com o motivo inteiro, que a guarda seguinte não imita.
- **Auxiliar do `varrer`:** ignora só o `.lixo`, que não é cópia; a contagem exata das linhas segue e acusaria uma linha a mais.

## Specs de mutação
As cinco specs existentes mudam só o texto procurado e o trocado; guarda e testes declarados são os mesmos. A conferência de origin virou uma função usada em dois pontos, e a spec nova tem um mutante para cada ponto. As seis specs estão verdes no CI.

## Limites declarados no PR
A escrita de um processo que já está dentro da pasta, depois da conferência no `.lixo/`, e o `rm -rf` do `forge-fechar` são de outro corte e não entram neste veredito.

afrouxamento real: não. Nenhuma recusa saiu; a conferência de origin da cópia destacada mudou de lugar e passou a valer para toda cópia do `limpar`, e o clone ganhou as recusas que a worktree já tinha.

- ci: aaaa266afb3df627f79b716737cd887124632d15 verde
