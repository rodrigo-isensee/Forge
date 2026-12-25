### Corrigido
- `forge-abrir-pr`: aceita o arquivo com acento, aspas ou barra invertida no nome que o brief declara, lendo os nomes do diff como a entrega; com `--brief`, recusa o nome com caractere de controle, separador Unicode ou byte fora do UTF-8, mesmo em pasta declarada, e sai com 2 se o git não listar os arquivos (v052 E900.252).
