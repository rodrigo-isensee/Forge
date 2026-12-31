### Alterado
- Testes do `forge-fechar` mais rápidos: o repositório de partida é montado uma vez por processo e copiado para cada teste, e os `gh`, `git` e `forge-check` falsos chamam o bash direto. Nenhum teste muda o que verifica e o `forge-fechar` não muda (v052 E900.1535)
