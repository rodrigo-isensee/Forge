### Corrigido
- hook agentes: o ritmo do projeto se lê só de arquivo regular e até 64 KiB; um FIFO no lugar do `.forge/config.json` não prende mais essa leitura, e o config que existe mas não se lê (link, FIFO, arquivo maior) vale `econômico`, 1 agente por vez (E1.3555)
