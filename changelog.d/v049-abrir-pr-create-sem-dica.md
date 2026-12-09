### Alterado
- O `forge-abrir-pr` deixa de passar à tela a dica de 8 linhas do `gh event listen` que o `gh pr create` escreve no stderr quando sai com 0; a URL do PR segue no stdout, e o erro do `gh` com código diferente de 0 sai inteiro, junto do código (GH-DICA-EVENT-LISTEN).
