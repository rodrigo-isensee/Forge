### Corrigido
- O `forge-init` recusa a pasta pessoal e a raiz do sistema como destino, seja qual for o caminho digitado, como o `forge adotar` já fazia. Com `--sem-versionar`, recusa também o `.git/info/exclude` que é link simbólico. Nos dois casos ele sai com código 2 antes de mudar qualquer coisa e diz o que fazer.
