### Corrigido
- forge-copia: o manifesto do modelo de dependências é lido por fd, sem seguir link em nenhum nível e sem pendurar em FIFO (O_NOFOLLOW, O_NONBLOCK e fstat de arquivo comum), com a mesma lista de saída (COPIA-LEVE-DISCO, P2a).
