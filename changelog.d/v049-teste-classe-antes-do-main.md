### Corrigido
- Arquivos de teste com classe ou função depois do `if __name__ == "__main__":` passam a ter o bloco no fim, e o teste `tests/test_main_por_ultimo.py` barra a volta: rodado direto, o `unittest.main()` saía antes das classes de baixo, que não rodavam (v049 E1.709, TESTE-CLASSE-DEPOIS-DO-MAIN).
