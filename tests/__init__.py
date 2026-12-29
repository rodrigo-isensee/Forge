"""Carregado antes de todo módulo no modo dirigido (`python3 -m unittest tests.<módulo>`): a carga do `ambiente_git` tira do
processo o repositório do git herdado, e nenhuma chamada de teste, com ou sem `env=`, o recebe (TESTE-HERDA-GIT-DO-AMBIENTE).
O `discover -s tests` não carrega este arquivo; o `suite-paralela` e o `suite-partes` carregam o `ambiente_git` pelo
`guarda_git`, antes de lançar os processos. `test_ambiente_git.py` cobra os dois caminhos."""
from . import ambiente_git  # noqa: F401
