"""O `bin/forge-check` num `fork` do processo do teste (E900.1697). Não é módulo de teste.

O lançador de `apoio_forge_check_rapido` paga em cada chamada a partida do interpretador, as importações e as expressões regulares.
Aqui o corpo do script roda uma vez no processo do teste, só para deixar em memória a biblioteca padrão e o cache do `re`, e o filho de
cada chamada o roda de novo, como `__main__`, no ambiente dado. Nenhum módulo de `bin/` ou `hooks/` passa ao filho: o que ele lê na
carga (`Path.home()`) é lido outra vez."""
import importlib.machinery
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
_PROPRIAS = (str(RAIZ / "bin") + os.sep, str(RAIZ / "hooks") + os.sep)
_CODIGO = []


def _esquecer_modulos(nomes):
    """Tira de `sys.modules`, entre os `nomes`, o que veio de `bin/` e `hooks/`: a próxima importação relê o arquivo."""
    for nome in nomes:
        if str(getattr(sys.modules[nome], "__file__", None) or "").startswith(_PROPRIAS):
            del sys.modules[nome]


def _codigo():
    """O código do script, compilado e aquecido uma vez; o `sys.path` e os módulos do pai voltam ao que eram."""
    if not _CODIGO:
        carregador = importlib.machinery.SourceFileLoader("forge_check_aquecimento", str(FORGE_CHECK))
        codigo = carregador.get_code(carregador.name)
        caminho, modulos = list(sys.path), set(sys.modules)
        try:
            exec(codigo, {"__name__": carregador.name, "__file__": str(FORGE_CHECK)})
        finally:
            sys.path[:] = caminho
            _esquecer_modulos(set(sys.modules) - modulos)
        _CODIGO.append(codigo)
    return _CODIGO[0]


def _filho(codigo, args, env, cwd, saida, erro):
    """No filho: troca saídas, ambiente, `argv` e `sys.path`, roda o script como `__main__` e termina o processo."""
    rc = 1
    try:
        os.dup2(saida.fileno(), 1)
        os.dup2(erro.fileno(), 2)
        sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
        sys.stderr = open(2, "w", encoding="utf-8", errors="backslashreplace", closefd=False)
        os.environ.clear()
        os.environ.update(env)
        os.chdir(cwd or ".")
        tempfile.tempdir = None  # o do pai fica guardado no módulo; o processo novo o leria do próprio TMPDIR
        _esquecer_modulos(list(sys.modules))
        sys.argv = [str(FORGE_CHECK), *args]
        sys.path[0] = str(FORGE_CHECK.parent)
        principal = sys.modules["__main__"] = type(sys)("__main__")
        principal.__file__ = str(FORGE_CHECK)
        exec(codigo, principal.__dict__)
        rc = 0
    except SystemExit as fim:
        if isinstance(fim.code, int) or fim.code is None:
            rc = fim.code or 0
        else:
            print(fim.code, file=sys.stderr)
    except BaseException:
        traceback.print_exc()
    finally:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(rc)  # sem atexit nem limpeza herdados do processo do teste


def rodar_forge_check(args, env, cwd=None):
    """`CompletedProcess` (texto) do `bin/forge-check args` com o ambiente `env`, no diretório `cwd` (padrão: o atual)."""
    codigo = _codigo()
    args, env = [str(a) for a in args], dict(env)  # o `os.environ` dado é copiado antes de o filho o limpar
    with tempfile.TemporaryFile() as saida, tempfile.TemporaryFile() as erro:
        sys.stdout.flush()
        sys.stderr.flush()
        pid = os.fork()
        if pid == 0:
            _filho(codigo, args, env, cwd, saida, erro)
        rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        textos = []
        for arquivo in (saida, erro):
            arquivo.seek(0)
            textos.append(arquivo.read().decode("utf-8").replace("\r\n", "\n").replace("\r", "\n"))
    return subprocess.CompletedProcess([str(FORGE_CHECK), *args], rc, *textos)
