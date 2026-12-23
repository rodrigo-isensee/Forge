### Corrigido
- Doutor: o SessionStart apaga o registro `abertura` da sessão anterior antes de pedir a trava do `.forge/run`. Com a trava presa por outro processo ou trocada por uma fila, o hook parava até o `timeout` e deixava o registro velho no disco (E1.3554)
