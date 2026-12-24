### Corrigido
- forge-fechar: o git que o script roda numa cópia ignora mais programas definidos nela; os ganchos de envio do repositório e a config do usuário seguem valendo (E1.3662)
- forge-fechar: antes de começar, confere a pasta de ganchos configurada na cópia e o destino do envio; na cópia fora do esperado, recusa e diz como corrigir (E1.3699)
- forge-fechar: confere também o destino da busca e a configuração de rede da cópia; a do usuário segue valendo (E1.3715, E1.3736, E1.3885)
