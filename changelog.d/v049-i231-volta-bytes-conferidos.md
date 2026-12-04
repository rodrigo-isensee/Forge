### Corrigido
- forge-check: a contagem de voltas tira o próprio brief pela identidade (st_dev, st_ino) e pelo sha256 dos bytes que a conferência leu, passados pelo chamador, sem reler o caminho; testes de ponta a ponta dos ataques AT1 a AT3 do I-231
