### Corrigido
- tests/test_sempre_atual: os pids fictícios do /proc dublado do `ProcFalso` ficam acima do pid do teste e não colidem mais com o pid pequeno que o namespace do sandbox lhe dá (FileExistsError), e um teste prova que a rodada em processo não recusa com um `claude` acima do teste, com a guarda valendo fora dela (I-186).
