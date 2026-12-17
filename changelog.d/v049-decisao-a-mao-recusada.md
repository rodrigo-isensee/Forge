### Corrigido
- Hook conformidade: a linha `DECISÃO DO DONO` nova escrita à mão no pedido (Write, Edit, MultiEdit ou NotebookEdit) é recusada na hora, também na sessão do Forge, e não só na instrução seguinte; quem a grava é o `forge-check anotar --tipo decisao`. O hook reconhece a decisão pelo mesmo predicado do leitor, também na trava de remoção (v049 E1.2657).
