"""v049 E1.578 (cartão MEDIR-MAQUINA-RELOGIO-E-DUPLA-ANOTACAO, ideias I-291 e I-293): o hook `medir-maquina`
segue anotando com a data do arquivo das medidas no futuro e anota uma linha só quando duas chamadas passam juntas
do intervalo de 5 min. Vermelhos sem o trecho do dono em hooks/medir-maquina.py, de propósito (o time não muda
hooks/); verdes com ele. O caso da data futura roda o hook de verdade (subprocesso, ambiente limpo, `python3 -I`);
o das chamadas paralelas carrega o módulo e prende as duas chamadas juntas, depois da guarda, com uma barreira."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "medir-maquina.py"
AMOSTRA = "1000\t2026-12-03T00:00:00-0300\t7\t100\t200\t1.0 2.0 3.0\n"


def carregar():
    spec = importlib.util.spec_from_file_location("medir_maquina_relogio_sob_teste", HOOK)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class MedirMaquinaRelogio(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="forge-medir-relogio-")
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.arquivo = self.tmp / "forge-contrib" / "medidas.tsv"
        self.arquivo.parent.mkdir(parents=True)
        self.arquivo.write_text(AMOSTRA, encoding="utf-8")
        self.cgroup = self.tmp / "cgroup"
        self.cgroup.mkdir()
        (self.cgroup / "memory.current").write_text("1234567\n", encoding="utf-8")
        (self.cgroup / "memory.max").write_text("12884901888\n", encoding="utf-8")

    def rodar(self):
        ambiente = {"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "LANG": "C.UTF-8",
                    "FORGE_MEDIDAS": str(self.arquivo), "FORGE_CGROUP": str(self.cgroup)}
        r = subprocess.run([sys.executable, "-I", str(HOOK)], env=ambiente, input="{}",
                           capture_output=True, text=True, timeout=30)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def linhas(self):
        return self.arquivo.read_text(encoding="utf-8").splitlines()

    def test_i293_data_no_futuro_nao_para_a_anotacao_e_o_intervalo_volta_a_valer(self):
        futuro = time.time() + 2 * 86400  # `touch -d +2 days`, ou o relógio do container voltou
        os.utime(self.arquivo, (futuro, futuro))
        self.rodar()
        self.assertEqual(len(self.linhas()), 2, "com a data no futuro o hook parou de anotar")
        self.assertLess(abs(self.arquivo.stat().st_mtime - time.time()), 60, "a anotação traz a data de volta a agora")
        self.rodar()
        self.assertEqual(len(self.linhas()), 2, "depois da anotação o intervalo de 5 min volta a valer")

    def test_i291_duas_chamadas_paralelas_depois_do_intervalo_anotam_uma_linha_so(self):
        velho = time.time() - 301
        os.utime(self.arquivo, (velho, velho))
        modulo = carregar()
        original = modulo.linha
        barreira = threading.Barrier(2, timeout=3)

        def linha_presa(agora):  # as duas chamadas que passaram da guarda esperam uma pela outra antes de escrever
            try:
                barreira.wait()
            except threading.BrokenBarrierError:
                pass  # só uma passou da guarda: segue sozinha
            return original(agora)

        modulo.linha = linha_presa
        erros = []

        def chamar():
            try:
                modulo.anotar(str(self.arquivo), time.time())
            except Exception as erro:  # noqa: BLE001 - o teste afirma que não houve erro
                erros.append(erro)

        fios = [threading.Thread(target=chamar) for _ in range(2)]
        for fio in fios:
            fio.start()
        for fio in fios:
            fio.join(10)
        self.assertEqual(erros, [])
        self.assertEqual(len(self.linhas()), 2, "duas chamadas paralelas anotaram duas linhas")


if __name__ == "__main__":
    unittest.main()
