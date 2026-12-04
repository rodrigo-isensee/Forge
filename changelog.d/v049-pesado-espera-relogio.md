### Corrigido
- hook pesado: a espera da fila mede o prazo pelo relógio (time.monotonic), com margem abaixo do timeout de 300 s, e recusa pelo hook em vez de o runtime matá-lo e liberar o comando sem a vez; python3 -W/-X, bash -ec e bash --norc -c contam como pesados; comentários que diziam que o hook nunca recusa corrigidos (E1.12)
