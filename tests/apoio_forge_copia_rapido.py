"""Apoio dos testes do `bin/forge-copia`: menos trabalho repetido (TESTES-20-MAIS-LENTOS, corte 3). Não é módulo de teste.

`programa(caminho)` roda `caminho` com `python3 -I` sem recompilar o forge-copia a cada chamada: o bytecode é compilado uma vez
por processo de teste, numa pasta temporária, e o filho só o usa se os bytes de `caminho` forem os da compilação (a cópia que um
teste ou um mutante alterou é compilada de novo, sem depender de data nem de tamanho).
`uma_vez_por_classe(preparar)` roda o preparo caro uma vez por classe e devolve a árvore, no mesmo caminho, aos testes seguintes.
"""
import atexit
import copy
import functools
import marshal
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FORGE_COPIA = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"

LANCADOR = (
    "import marshal, sys, types\n"
    "fonte, codigo, caminho = sys.argv[1:4]\n"
    "sys.argv = sys.argv[3:]\n"
    "with open(caminho, 'rb') as a:\n"
    "    atual = a.read()\n"
    "with open(fonte, 'rb') as a:\n"
    "    igual = a.read() == atual\n"
    "if igual:\n"
    "    with open(codigo, 'rb') as a:\n"
    "        objeto = marshal.load(a)\n"
    "else:\n"
    "    objeto = compile(atual, caminho, 'exec', dont_inherit=True)\n"
    "modulo = types.ModuleType('__main__')\n"
    "modulo.__file__ = caminho\n"
    "sys.modules['__main__'] = modulo\n"
    "exec(objeto, modulo.__dict__)\n")


@functools.cache
def compilado():
    """(fonte, código) do forge-copia numa pasta temporária que sai com o processo."""
    pasta = tempfile.mkdtemp(prefix="forge-copia-bytecode-")
    atexit.register(shutil.rmtree, pasta, True)
    fonte, codigo = os.path.join(pasta, "fonte"), os.path.join(pasta, "codigo")
    dados = FORGE_COPIA.read_bytes()
    Path(fonte).write_bytes(dados)
    Path(codigo).write_bytes(marshal.dumps(compile(dados, str(FORGE_COPIA), "exec", dont_inherit=True)))
    return fonte, codigo


def programa(caminho, carga=""):
    """O começo da linha de comando; os argumentos do forge-copia vêm depois. `carga` roda antes, no mesmo processo."""
    return [sys.executable, "-I", "-c", carga + LANCADOR, *compilado(), str(caminho)]


def roda(teste, destino, *extra):
    """O `tfc.Instalar.roda` (clone com a cópia do forge-copia do teste, `teste.bin`) pelo lançador daqui."""
    return subprocess.run([*programa(teste.bin), "clone", str(destino), "--branch", "melhoria/i", "--origem", str(teste.origem), *extra],
                          cwd=teste.origem, env=teste.env, capture_output=True, text=True)


def apagar(raiz):
    """Apaga a árvore devolvida, mesmo com pasta que o teste deixou sem permissão."""
    for pasta, dirs, _ in os.walk(raiz):
        for n in dirs:
            c = os.path.join(pasta, n)
            if not os.path.islink(c):
                os.chmod(c, 0o700)
    shutil.rmtree(raiz)


def uma_vez_por_classe(preparar):
    """O preparo do primeiro teste da classe vale para os demais: a mesma árvore, no mesmo caminho, e os mesmos atributos."""
    def devolver(teste):
        classe = type(teste)
        salvo = classe.__dict__.get("_preparo_salvo")
        if salvo is None:
            raiz = teste.home.parent
            preparar(teste)
            guarda = tempfile.mkdtemp(prefix="forge-copia-preparo-")
            classe.addClassCleanup(apagar, guarda)
            shutil.copytree(raiz, os.path.join(guarda, "t"), symlinks=True)
            estado = copy.deepcopy({k: v for k, v in vars(teste).items() if not k.startswith("_")})
            classe._preparo_salvo = (raiz, guarda, estado)
            classe.addClassCleanup(delattr, classe, "_preparo_salvo")
            return
        raiz, guarda, estado = salvo
        os.mkdir(raiz, 0o700)  # o caminho está livre: o teste anterior apagou a árvore dele
        teste.addCleanup(apagar, raiz)
        shutil.copytree(os.path.join(guarda, "t"), raiz, symlinks=True, dirs_exist_ok=True)
        vars(teste).update(copy.deepcopy(estado))
    return devolver
