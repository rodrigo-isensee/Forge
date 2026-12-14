### Corrigido
- O mktemp falso de tests/test_fechar_log_check.py põe a pasta temporária e o caminho do mktemp real entre aspas (shlex.quote) e confere que o mktemp existe; um caminho com espaço ou aspa não quebra mais o teste (v049 E1.2067).
