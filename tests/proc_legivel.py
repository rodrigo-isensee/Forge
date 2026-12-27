"""O /proc dos testes do bin/forge-copia, sem os processos que negam a leitura (COPIA-EM-USO-FICA, v049 E1.4118).

O varrer conta a leitura negada como cópia em uso, e a máquina que roda a suíte (o CI, o sandbox) tem processo de outro usuário que
nega sempre: sem isto, nenhuma cópia sairia em teste nenhum. Só o nome do processo que nega sai da lista do /proc; os outros, com os
filhos do teste, seguem à vista. A negação tem teste próprio, com o erro fingido, em test_forge_copia_em_uso.py."""
import os
from pathlib import Path
from unittest import mock

_listar = os.listdir
# Vai na frente do programa que o teste roda com `python3 -I -c`.
CARGA = f"import os, sys\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\nimport proc_legivel\nos.listdir = proc_legivel.listar\n"


def legivel(pid):
    try:
        for n in ("cwd", "root", *(f"fd/{f}" for f in _listar(f"/proc/{pid}/fd"))):
            try:
                os.readlink(f"/proc/{pid}/{n}")
                os.stat(f"/proc/{pid}/{n}")
            except (FileNotFoundError, ProcessLookupError):
                pass
    except OSError as e:
        return isinstance(e, (FileNotFoundError, ProcessLookupError))
    return True


def listar(caminho="."):
    nomes = _listar(caminho)
    return [n for n in nomes if not n.isdigit() or legivel(n)] if caminho == "/proc" else nomes


def programa(caminho):
    """Os argumentos do python3 que rodam o programa `caminho` com o /proc daqui; os dele vêm depois."""
    return ["-I", "-c", f"{CARGA}import runpy\nsys.argv[0] = {str(caminho)!r}\nrunpy.run_path(sys.argv[0], run_name='__main__')"]


def ligar(teste):
    """O mesmo /proc para o módulo que o teste carrega no próprio processo."""
    troca = mock.patch.object(os, "listdir", listar)
    troca.start()
    teste.addCleanup(troca.stop)
