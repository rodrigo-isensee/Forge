### Corrigido
- forge-testes: o arquivo de exemplo mudado numa subpasta de tests/ (como tests/hooks/conformidade/) leva ao plano local quem o lê, achado pelo caminho que o próprio teste monta, sem lista à mão; antes, o `--afetados` e o caminho pedido davam 0 módulos. O plano do diff sem opção segue na suíte completa (FORGE-TESTES-MAPA-E-EQUIVALENTE T2, v052 E900.1537)
