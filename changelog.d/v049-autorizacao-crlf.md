### Corrigido
- A frente do parecer em `bin/forge_autorizacao.py` lê o fim de linha CRLF como LF: com CRLF ela lia vazio e a autorização sumia; o `\r` solto segue sem quebrar linha (cartão AUTORIZACAO-FRENTE-CRLF).
