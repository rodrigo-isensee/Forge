### Adicionado
- forge-vigiar-ci: a cada leitura, grava o batimento vigia-ci.json (versão, hora e alvo; modo 0600) ao lado do agentes.json, para o hook vigia saber sem rede se o último envio tem vigia; fora de repositório, sem a pasta de estado ou com erro de escrita, nada é gravado e a saída não muda (O6-VIGIA-CI-POR-PR PR-3, E14.1317)
