### Corrigido
- Teste do prefixo maiúsculo da correção de blob no histórico (tests/test_hist_parecer_sha_nao_commit.py) deixa de falhar ao acaso quando os 8 primeiros hex do blob são só dígitos (cerca de 2,3% das rodadas): o prefixo maiúsculo passa a ter sempre uma letra, com teste do vermelho (TESTE-HIST-PARECER-INSTAVEL, v049 E1.3014).
