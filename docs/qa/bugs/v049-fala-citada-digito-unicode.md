# Bug: FALA_CITADA aceita dígito Unicode como fala gravada

- **Severidade:** média (afrouxa uma recusa; nada é lido nem executado)
- **Responsável sugerido:** o autor do PR 1566 (`bin/forge-check`)
- **Estado:** corrigido em 5df68dbf (`[0-9]` no `FALA_CITADA`, sonda S1 no teste, mutante que volta o `\d`); verificado pelo QA na volta 1
- **Ambiente:** head 6d02e10c, Python 3.x, `re` em modo texto

## Passos
1. `import re`
2. `FALA_CITADA` do `bin/forge-check` (linha 9426) no `re.fullmatch` com `docs/pedidos/x/fala-` seguido de dígitos de largura total no lugar de `AAAAMMDD-HHMMSS-NN`.

## Esperado
Sem casamento: o nome não é o que `pedido fala --gravar` escreve, então a linha cai em `decisões: registro citado ausente` e reprova, como na base.

## Obtido
`True`: a citação sai como `decisões: fala citada ... (informativo)` e o brief deixa de reprovar.

## Evidência
Saída do `re.fullmatch` com o padrão copiado do código: `True`. Mesmo achado do parecer de segurança (A1). Correção: `[0-9]` no lugar de `\d`, com o caso nos testes e na spec de mutantes.
