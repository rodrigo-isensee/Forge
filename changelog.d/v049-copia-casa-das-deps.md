### Corrigido
- forge-copia --instalar: a cópia criada numa subpasta da pasta das cópias usa a mesma instalação comum que as outras. Antes, ela guardava a instalação dela ao lado da subpasta, onde o deps --selar nunca lê, e cada cópia dali instalava tudo de novo (COPIA-LEVE-DISCO, v049 E1.4186)
