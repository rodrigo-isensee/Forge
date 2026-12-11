"""Apoio dos testes do P2 (v049 E1.1504, ataques da E1.1503): a cópia do plugin que o `forge-check` executa (`bin/` inteiro,
`tests/catraca.py`, `scripts/reexecutar-provas.py` e o manifesto) e o `forge-check` de uma cópia carregado noutro processo, como o
hook o carrega (`SourceFileLoader`), com `-I -B`: sem a pasta do teste no caminho e sem `__pycache__` novo na cópia.

Os testes em si ficam em `test_pr_hook_rapido` (escritor e resultado do `pr`), `test_autorizacao` e `test_autorizacao_gravar`
(o `Gravado-por`) e `test_forge` (a cópia sem git, `CopiaSemGitPorConjunto`)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
APOIOS = ("tests/catraca.py", "scripts/reexecutar-provas.py")  # executados da cópia em uso pelo `pr` (A4 da segurança)
# Carrega o forge-check de argv[1] e roda o código de argv[2] com `fc` e `args` (o resto de argv); a última linha da saída é o JSON
# de `resultado`, ou o nome da exceção (e se é OSError) quando o código levanta.
CARREGA = """
import importlib.machinery, importlib.util, json, os, sys
from pathlib import Path
carregador = importlib.machinery.SourceFileLoader("forge_check", sys.argv[1])
spec = importlib.util.spec_from_loader("forge_check", carregador)
fc = importlib.util.module_from_spec(spec)
carregador.exec_module(fc)
args = sys.argv[3:]
try:
    exec(sys.argv[2])
    print(json.dumps({"resultado": resultado}))
except Exception as e:
    print(json.dumps({"excecao": type(e).__name__, "oserror": isinstance(e, OSError)}))
"""
# Religa a listagem de pastas (os.scandir, os.listdir) para a ordem invertida (T4): o escritor não pode depender dela.
INVERTE_A_LISTAGEM = """
_scandir, _listdir = os.scandir, os.listdir
class _Invertida:
    def __init__(self, it):
        self.it, self.itens = it, list(it)[::-1]
    def __enter__(self):
        return self
    def __exit__(self, *a):
        self.it.close()
    def __iter__(self):
        return iter(self.itens)
    def close(self):
        self.it.close()
os.scandir = lambda *a, **k: _Invertida(_scandir(*a, **k))
os.listdir = lambda *a, **k: list(reversed(_listdir(*a, **k)))
"""


def copiar_plugin(destino, so_o_script=False):
    """`destino` com o que o forge-check executa da cópia do plugin desta árvore: cada arquivo comum de `bin/` (sem o `__pycache__`),
    os APOIOS e o manifesto; com `so_o_script`, só o `bin/forge-check` (a cópia avulsa de `apoio_versao_defasada`)."""
    destino = Path(destino)
    (destino / "bin").mkdir(parents=True)
    nomes = ["forge-check"] if so_o_script else sorted(p.name for p in (RAIZ / "bin").iterdir() if p.is_file() and not p.is_symlink())
    for nome in nomes:
        shutil.copy(RAIZ / "bin" / nome, destino / "bin" / nome)
    for relativo in () if so_o_script else (*APOIOS, ".claude-plugin/plugin.json"):
        (destino / relativo).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / relativo, destino / relativo)
    return destino


def no_forge_check(forge_check, codigo, *args, preambulo="", env=None, timeout=60):
    """{"resultado": ...} ou {"excecao": nome, "oserror": bool} do `codigo` (que atribui `resultado`) rodado com o forge-check do
    caminho dado carregado noutro processo; `preambulo` roda depois da carga e antes do código."""
    ambiente = {k: v for k, v in (os.environ if env is None else env).items() if not k.startswith("PYTHON")}
    r = subprocess.run([sys.executable, "-I", "-B", "-c", CARREGA, str(forge_check), preambulo + "\n" + codigo, *map(str, args)],
                       capture_output=True, text=True, env=ambiente, timeout=timeout)
    linhas = r.stdout.strip().splitlines()
    if r.returncode or not linhas:
        raise AssertionError(f"o forge-check de {forge_check} não carregou (rc {r.returncode}): {r.stderr[-2000:]}")
    saida = json.loads(linhas[-1])
    saida["stderr"] = r.stderr
    return saida


def escritor(copia, preambulo=""):
    """O `escritor_do_resultado()` do forge-check da `copia` (a pasta do plugin), ou a exceção dele."""
    return no_forge_check(Path(copia) / "bin" / "forge-check", "resultado = fc.escritor_do_resultado()", preambulo=preambulo)


def escritor_do_plugin():
    """O escritor do forge-check desta árvore: o do PLUGIN que o hook carrega nos testes."""
    return escritor(RAIZ)
