### Corrigido
- O teste do forge-fechar chamado por link (tests/test_fechar_check_da_arvore.py) não falha mais ao acaso quando a pasta temporária sorteada forma ghu_ ou outro token que o log mascara: a pasta é sorteada de novo (v049 E1.1220).
