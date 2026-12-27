### Corrigido
- A prova de arquivo que a ferramenta não sabe conferir deixa de passar como certa: fora de `test -e|-f|-d|-s <caminho>`, com um caminho por prova, o `forge-check brief selar` recusa o brief e o `forge-check entrega` reprova. O brief já selado com outra forma sai corrigindo a linha e selando de novo.
