### Corrigido
- Hook conformidade: o link físico a HEAD, às refs e ao packed-refs pelo git rev-parse passa a ser recusado; o link simbólico e a cópia seguem livres. Teste do ataque em tests/test_hook_conformidade_furos.py; a guarda chega pelo trecho do dono v049-hook-furos-link (v049 E1.689).
