"""O /proc dos testes do bin/forge-copia, sem a leitura negada nem a de caminho longo demais da máquina (COPIA-EM-USO-FICA, v049 E1.4118).

O varrer conta a leitura negada como cópia em uso, e a máquina que roda a suíte (o CI, o sandbox) tem processo que nega: o de outro
usuário, sempre, e qualquer um no instante em que termina. Sem isto, nenhuma cópia sairia em teste nenhum. A negação vira, na hora da
leitura, a do processo que sumiu; os que dão para ler, com os filhos do teste, seguem à vista. O mesmo vale para o vizinho que está num
caminho acima de 4096 bytes (ENAMETOOLONG; v052 E900.627), como o de outro teste que roda ao lado. A ferramenta segue segurando a cópia
nos dois casos: cada um tem teste próprio, com o erro fingido por cima deste, em test_forge_copia_em_uso.py."""
import errno
import os
from pathlib import Path
from unittest import mock

# Vai na frente do programa que o teste roda com `python3 -I -c`.
CARGA = f"import os, sys\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\nimport proc_legivel\nproc_legivel.trocar().start()\n"


def sem_negar(original):
    def ler(caminho=".", *a, **k):
        try:
            return original(caminho, *a, **k)
        except OSError as e:
            if not isinstance(e, PermissionError) and e.errno != errno.ENAMETOOLONG:
                raise
            if str(caminho).startswith("/proc/"):
                raise ProcessLookupError(errno.ESRCH, "não lido, fora da conta no teste", caminho) from e
            raise
    for aceitas in (os.supports_dir_fd, os.supports_fd, os.supports_follow_symlinks):  # o shutil pergunta por elas
        aceitas.add(ler)
    return ler


def trocar():
    return mock.patch.multiple(os, listdir=sem_negar(os.listdir), readlink=sem_negar(os.readlink), stat=sem_negar(os.stat))


def programa(caminho):
    """Os argumentos do python3 que rodam o programa `caminho` com o /proc daqui; os dele vêm depois."""
    return ["-I", "-c", f"{CARGA}import runpy\nsys.argv[0] = {str(caminho)!r}\nrunpy.run_path(sys.argv[0], run_name='__main__')"]


def ligar(teste):
    """O mesmo /proc para o módulo que o teste carrega no próprio processo."""
    troca = trocar()
    troca.start()
    teste.addCleanup(troca.stop)
