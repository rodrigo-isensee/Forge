### Alterado
- forge-copia --instalar: as dependências instaladas pela própria cópia dividem os blocos primeiro com as do repositório principal, e a cópia irmã de mesmo lockfile só recebe o que sobrar (antes, a irmã vinha primeiro): a cópia que fica sozinha deixa de guardar o que o principal já tem. As defesas, os 60 s e o código de saída não mudam (COPIA-LEVE-DISCO, v052 E900.583)
