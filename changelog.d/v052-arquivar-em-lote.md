### Corrigido
- forge-check: as etapas conferidas do registro saem do git em lote (um for-each-ref e um rev-list), no lugar de até três processos por branch; gerar instrução não segura mais o registro por dezenas de segundos; se o lote falha, a resposta é a mesma e um aviso no stderr diz o passo que falhou (E900.74)
