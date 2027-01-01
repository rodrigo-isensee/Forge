"""O `bin/forge-testes` num fork do processo de teste, sem subir um interpretador por chamada. Não é módulo de teste.

`rodar(args, cwd, env)` equivale a `subprocess.run([sys.executable, ferramenta, *args], cwd=cwd, env=env, capture_output=True,
text=True)`: processo próprio, `__main__`, ambiente, pasta, saída e código de saída. O código é compilado dos bytes atuais do
arquivo, então a cópia alterada por um teste ou mutante vale. Não serve para `-I`, para quem lê a linha de comando do
processo nem para sinal enviado ao filho: esses seguem no `subprocess`.
"""
import atexit
import functools
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
compilar = functools.cache(lambda fonte, caminho: compile(fonte, caminho, "exec", dont_inherit=True))


def _filho(codigo, caminho, args, cwd, env, saida, erro):
    rc = 1
    try:
        os.dup2(saida.fileno(), 1)
        os.dup2(erro.fileno(), 2)
        sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
        sys.stderr = open(2, "w", encoding="utf-8", errors="backslashreplace", closefd=False)
        atexit._clear()  # os registrados pelo processo de teste são dele
        os.chdir(cwd)
        os.environ.clear()
        os.environ.update(env)
        tempfile.tempdir = None  # o TMPDIR é o do `env`
        sys.argv = [caminho, *args]
        sys.path[:] = [os.path.dirname(caminho), *(p for p in sys.path if p and not Path(p).is_relative_to(RAIZ))]
        try:
            exec(codigo, {"__name__": "__main__", "__file__": caminho})
            rc = 0
        except SystemExit as fim:
            rc = fim.code if isinstance(fim.code, int) else int(fim.code is not None)
            if not isinstance(fim.code, (int, type(None))):
                print(fim.code, file=sys.stderr)
        except BaseException:
            traceback.print_exc()
        atexit._run_exitfuncs()
        sys.stdout.flush()
        sys.stderr.flush()
    finally:
        os._exit(rc)


def rodar(args, cwd, env, ferramenta=FERRAMENTA):
    caminho = str(ferramenta)
    codigo = compilar(Path(caminho).read_bytes(), caminho)
    with tempfile.TemporaryFile() as saida, tempfile.TemporaryFile() as erro:
        sys.stdout.flush()
        sys.stderr.flush()
        pid = os.fork()
        if not pid:
            _filho(codigo, caminho, list(args), cwd, env, saida, erro)
        rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        textos = []
        for arquivo in (saida, erro):
            arquivo.seek(0)
            textos.append(arquivo.read().decode("utf-8").replace("\r\n", "\n"))
    return subprocess.CompletedProcess([sys.executable, caminho, *args], rc, *textos)
