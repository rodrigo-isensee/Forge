"""O `bin/forge-check` num `fork` do processo do teste (E900.1697). Não é módulo de teste.

O lançador de `apoio_forge_check_rapido` paga em cada chamada a partida do interpretador, as importações e as expressões regulares.
Aqui o corpo do script roda uma vez no processo do teste, só para deixar em memória a biblioteca padrão e o cache do `re`, e o filho de
cada chamada o roda de novo, como `__main__`, no ambiente dado. Nenhum módulo do repositório (`bin/`, `hooks/`, `tests/`) passa ao filho:
o que ele lê na carga (`Path.home()`) é lido outra vez, e o `sys.path` é o de um processo novo, sem as entradas do pai.
Ao sair, o filho roda só o `atexit` e o `weakref.finalize` que o script registrou. O que o `os._exit` ainda pula: esperar linha de execução
solta e descarregar arquivo que o script deixe aberto. Troca que o pai faça na biblioteca padrão (`mock.patch`) chega ao filho."""
import atexit
import importlib.machinery
import json
import os
import subprocess
import sys
import tempfile
import traceback
import weakref
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
_PROPRIAS = (str(RAIZ) + os.sep,)
# O `sys.path` de um interpretador novo, sem o do script, o `PYTHONPATH` e o do usuário: o do pai vem mudado pelos testes.
_CAMINHO_LIMPO = json.loads(subprocess.run([sys.executable, "-I", "-c", "import json, sys; print(json.dumps(sys.path))"],
                                           capture_output=True, text=True, check=True).stdout)
_CODIGO = []


def _esquecer_modulos(nomes):
    """Tira de `sys.modules`, entre os `nomes`, o que veio do repositório: a próxima importação relê o arquivo."""
    for nome in nomes:
        modulo = sys.modules[nome]
        origens = [getattr(modulo, "__file__", None), *getattr(modulo, "__path__", ())]  # o pacote sem `__init__` só tem `__path__`
        if any(str(origem).startswith(_PROPRIAS) for origem in origens if origem):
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
        atexit._clear()  # o que o pai registrou não roda aqui: apagaria as pastas temporárias dele
        weakref.finalize._registry.clear()
        weakref.finalize._registered_with_atexit = False  # o primeiro `finalize` do script volta a se registrar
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
        pythonpath = env["PYTHONPATH"].split(os.pathsep) if env.get("PYTHONPATH") else []
        sys.path[:] = [str(FORGE_CHECK.parent), *map(os.path.abspath, pythonpath), *_CAMINHO_LIMPO]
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
            atexit._run_exitfuncs()
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(rc)  # sem voltar à suíte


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
