### Corrigido
- `forge-copia limpar`: não corre mais junto com o `varrer --apagar` nem com o `deps --selar`; com a limpeza geral em curso, a cópia fica, com o motivo, e basta repetir o comando. A sobra de uma cópia abaixo de outra pasta passa a ficar no `.lixo/` da pasta das cópias, onde o `varrer --apagar` a termina (v052 E900.747).
