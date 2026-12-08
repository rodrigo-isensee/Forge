### Corrigido
- `forge-mutante --cobertura` no texto que não é Python: a faixa de linhas de cada mutante sai uma vez por arquivo (10 mil hunks e 16 mutantes, de uns 20 s para menos de 1 s); `de` repetido no arquivo não cobre, como no `mutar`; U+2028 e U+2029 no caminho saem `?`; a linha sem mutante sai `texto sem mutante`, distinta da condição Python que conta no rc.
