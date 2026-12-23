### Corrigido
- tests/test_forge.py: toda chamada a ferramenta do Forge recebe o ambiente sem o `GIT_*` herdado; a suíte rodada de dentro de um hook do git não age mais sobre o repositório dele, e uma leitura por `ast` reprova a chamada nova que herde (E1.3534)
