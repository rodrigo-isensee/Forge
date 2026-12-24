### Corrigido
- Doutor: o SessionStart anula o registro `abertura` da sessão anterior (grava `null`, que vale como ausente) antes de pedir a trava do `.forge/run`. Com a trava presa por outro processo ou trocada por uma fila, o hook parava até o `timeout` e deixava o registro velho no disco (E1.3554)
