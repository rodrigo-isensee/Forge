"""O `bin/forge-testes` num fork do processo de teste (E900.1847). Não é módulo de teste.

É o `apoio_forge_check_fork` (PR 2088), sem cópia do código dele: uma instância própria do módulo, com o script trocado.
`rodar(args, cwd, env)` responde como `subprocess.run([sys.executable, ferramenta, *args], ..., capture_output=True, text=True)`.
Não serve para `-I`, para quem lê a linha de comando do processo nem para sinal enviado ao filho: esses seguem no `subprocess`.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("apoio_fork_do_forge_testes",
                                               Path(__file__).resolve().parent / "apoio_forge_check_fork.py")
_fork = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fork)
FERRAMENTA = _fork.FORGE_CHECK = _fork.RAIZ / "bin" / "forge-testes"


def rodar(args, cwd, env):
    return _fork.rodar_forge_check(args, env, cwd)
