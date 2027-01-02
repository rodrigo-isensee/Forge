### Alterado
- Os testes de `tests/test_testes_tocados.py` rodam em menos tempo: as chamadas comuns do `forge-testes` usam um fork do processo de teste, em vez de um interpretador novo, e cada plano sobre a árvore real lê cada arquivo uma vez só (v052 E900.1847).
