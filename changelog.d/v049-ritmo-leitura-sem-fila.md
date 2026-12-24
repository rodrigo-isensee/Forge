### Corrigido
- hooks agentes e vigia: o ritmo do projeto sai do `.forge/config.json` que o hook já leu, sem abrir o arquivo de novo; trocado por um FIFO depois dessa leitura, ele não prende mais o hook (E1.3555)
