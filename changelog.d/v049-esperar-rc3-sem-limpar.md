### Corrigido
- Skill esperar-estado: o embrulho do envio longo grava o código real (`echo "rc=$?"`), e a saída 3 do `forge-fechar` (integrado, limpeza pendente) deixa de aparecer como `rc=1` (v049 E1.774).
