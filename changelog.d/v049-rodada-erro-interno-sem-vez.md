### Corrigido
- hook pesado: no `--rodada`, o erro interno sai 4 (sem a vez), não o 0 da vez pega, e duas rodadas pesadas não correm mais juntas por causa dele; o contrato sem uma das saídas falha antes de pedir a vez; o hook comum segue liberando no erro interno (E1.3553)
