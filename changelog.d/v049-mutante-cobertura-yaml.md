### Alterado
- `forge-mutante --cobertura` no `.yml` e `.yaml`: a chave `if:` ou `run:` nova (com o corpo de `run: |`, uma linha por bloco) é guarda e sai `coberta` ou `sem mutante`, que conta no código de saída como a condição Python; as outras linhas do YAML seguem `texto sem mutante`, fora do rc; YAML com tabulação na coluna 0 sai `não coberto`.
