### Corrigido
- Os falsos chmod e check-lento de tests/test_fechar_log_check.py põem o caminho do registro e o do check entre aspas (shlex.quote), e os dois caminhos têm espaço no nome; uma pasta temporária com espaço não quebra mais o teste (v049 E1.2080).
