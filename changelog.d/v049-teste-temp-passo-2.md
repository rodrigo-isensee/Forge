### Corrigido
- testes: com o TMPDIR dentro da cópia, a carga de tests/modelo_git.py desvia o tempfile do processo e o TMPDIR dos filhos para a base fora dela; as chamadas de mkdtemp e TemporaryDirectory sem dir deixam de cair na cópia (passo 2 do TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA)
