### Adicionado
- forge_disco: tamanho_da_copia mede os bytes que uma cópia de trabalho ocupa de fato (sem seguir atalho, cada inode uma vez, alternates fora, erro com o caminho em vez de 0), e cabe_na_meta compara isso com a árvore de trabalho mais FOLGA_COPIA_MB = 10 (DECISÃO DO DONO D0 de 14/12; COPIA-LEVE-DISCO, v049 E1.2266 e E1.2274)
