### Corrigido
- Tamanho do item (TAMANHO-NUMSTAT-BINARIO, v048 E14.1135): o arquivo de código que sai sem contagem no `git diff --numstat` (binário, ou texto marcado `-diff` no `.gitattributes`) contava 0 linhas e escondia o item do teto de 150 do H1; agora vale o teto mais um e o item só passa com `teto: excedido, <n> linhas, <motivo>` no corpo do PR. Fora do código, o binário segue sem contar.
