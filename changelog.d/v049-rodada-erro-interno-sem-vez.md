### Corrigido
- hook pesado: no `--rodada`, o erro interno sai 4 (sem a vez), não o 0 da vez pega: o cliente passa a ler "sem a vez", e o que cada um faz sem ela não muda (o `forge-mutante` mede a máquina; o `forge-testes` segue sem a vez); o contrato sem uma das saídas falha antes de pedir a vez; o hook comum segue liberando no erro interno (E1.3553)
