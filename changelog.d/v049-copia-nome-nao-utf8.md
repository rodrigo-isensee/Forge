### Corrigido
- forge-copia limpar e varrer não caem mais com UnicodeDecodeError diante de arquivo de nome não UTF-8 na cópia: a cópia fica (rc 2, como qualquer arquivo não limpo), o .pyc de nome não UTF-8 no __pycache__ segura e o caminho sai escapado, nunca cru (v049 E1.961, COPIA-LIMPAR-NOME-NAO-UTF8)
