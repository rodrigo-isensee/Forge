### Corrigido
- forge-fechar recusa número com dígito de outra escrita (U+0663, largura cheia) em qualquer locale: a faixa das esperas, o GIT_CONFIG_COUNT e a trava por PR conferem com [0123456789], e o test_fechar_faixas fica verde com bash 5.3 e LANG=en_US.UTF-8 (v049 E1.646)
