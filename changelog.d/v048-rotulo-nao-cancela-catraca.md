### Corrigido
- Pôr o rótulo não cancela mais a rodada da Catraca em andamento (o cancelado ficava preso na checagem obrigatória); o evento mais novo do PR continua decidindo: grupo único por PR, e só `labeled` fica na fila sem cancelar, enquanto `unlabeled`, edição e push cancelam a rodada velha (E14.1322)
