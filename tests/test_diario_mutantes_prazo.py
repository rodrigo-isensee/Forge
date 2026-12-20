"""v049 E1.2245 (cartão CI-DIARIO-QUEBROU-NA-DEVELOP): cada spec do job `mutantes` do diario.yml roda sob prazo próprio."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIARIO = (RAIZ / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")

# forge-mutante falso: grava os argumentos (um por linha, a chamada fecha com ---) e age pelo nome da spec
FALSO = """import sys, time
with open("chamadas.txt", "a", encoding="utf-8") as f:
    f.write("\\n".join(sys.argv[1:]) + "\\n---\\n")
spec = sys.argv[1]
if "lenta" in spec:
    time.sleep(30)
sys.exit(1 if "viva" in spec else 0)
"""


class DiarioMutantesPrazoPorSpec(unittest.TestCase):
    """A spec que passa do prazo sai nomeada (`mutante sem fim em 900 s em: <spec>`), marca ruim=1 e o laço segue: o job
    termina com exit 1 dentro dos 60 min em vez de `cancelled`. O laço do passo é extraído do yml e executado de verdade."""

    def job(self):
        return DIARIO.split("\n  mutantes:\n", 1)[1].split("\n  cartao:\n", 1)[0]

    def laco(self):
        inicio = "          command -v timeout"
        corpo = inicio + self.job().split(inicio, 1)[1].split('exit "$ruim"', 1)[0] + 'exit "$ruim"'
        self.assertEqual(corpo.count("timeout 900 python3 bin/forge-mutante $linha"), 1)
        corpo = corpo.replace("timeout 900 ", "timeout 1 ")  # o prazo reduzido só no texto extraído
        return "\n".join(linha[10:] for linha in corpo.splitlines())

    def roda(self, specs, com_timeout=True):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "bin").mkdir()
        (tmp / "bin" / "forge-mutante").write_text(FALSO, encoding="utf-8")
        (tmp / "fatia.txt").write_text("".join(s + "\n" for s in specs), encoding="utf-8")
        caminho = tmp / "caminho"
        caminho.mkdir()
        os.symlink(sys.executable, caminho / "python3")
        if com_timeout:
            os.symlink(shutil.which("timeout"), caminho / "timeout")
        env = {"PATH": str(caminho), "RUNNER_TEMP": str(tmp), "GITHUB_STEP_SUMMARY": str(tmp / "resumo.md")}
        r = subprocess.run([shutil.which("bash"), "--noprofile", "--norc", "-eo", "pipefail", "-c", self.laco()], cwd=tmp,
                           env=env, capture_output=True, text=True, timeout=25)
        chamadas = (tmp / "chamadas.txt").read_text(encoding="utf-8") if (tmp / "chamadas.txt").exists() else ""
        resumo = (tmp / "resumo.md").read_text(encoding="utf-8") if (tmp / "resumo.md").exists() else ""
        return r, chamadas, resumo, tmp

    def test_spec_lenta_sai_nomeada_e_o_laco_segue(self):
        r, chamadas, _, _ = self.roda(["tests/mutantes/a-lenta.json", "tests/mutantes/b.json"])
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("mutante sem fim em 900 s em: tests/mutantes/a-lenta.json", r.stdout)
        self.assertNotIn("vivo ou inválido", r.stdout)
        self.assertIn("tests/mutantes/b.json", chamadas)  # a spec seguinte da fatia ainda roda

    def test_todas_verdes_saem_zero_sem_linha_de_prazo(self):
        r, _, _, _ = self.roda(["tests/mutantes/a.json", "tests/mutantes/b.json"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("mutante sem fim", r.stdout)

    def test_mutante_vivo_continua_vivo_e_nao_vira_prazo(self):
        r, _, _, _ = self.roda(["tests/mutantes/a-viva.json", "tests/mutantes/b.json"])
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("mutante vivo ou inválido em: tests/mutantes/a-viva.json", r.stdout)
        self.assertNotIn("mutante sem fim", r.stdout)

    def test_ids_seguem_como_argumento_e_nome_malicioso_nao_executa(self):
        r, chamadas, _, tmp = self.roda(["tests/mutantes/a.json --ids M1,M2", "tests/mutantes/x;touch PWN1.json",
                                         "tests/mutantes/$(touch PWN2).json"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/a.json\n--ids\nM1,M2\n--processos\n2\n---\n", chamadas)
        self.assertIn("tests/mutantes/x;touch\nPWN1.json\n", chamadas)
        self.assertIn("tests/mutantes/$(touch\nPWN2).json\n", chamadas)
        self.assertEqual(sorted(p.name for p in tmp.iterdir() if p.name.startswith("PWN")), [])

    def test_sem_timeout_no_runner_falha_fechado(self):
        r, chamadas, resumo, _ = self.roda(["tests/mutantes/a.json"], com_timeout=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "timeout ausente do runner: nenhuma spec roda sem prazo\n")  # sai na causa, antes do laço
        self.assertEqual((chamadas, resumo), ("", ""))  # nenhuma spec roda sem prazo

    def test_resumo_tem_uma_linha_por_spec_com_os_segundos(self):
        _, _, resumo, _ = self.roda(["tests/mutantes/a-lenta.json", "tests/mutantes/b.json --ids M1"])
        linhas = resumo.splitlines()
        self.assertEqual(len(linhas), 2, resumo)
        self.assertRegex(linhas[0], r"^spec tests/mutantes/a-lenta\.json [0-9]+ s$")
        self.assertRegex(linhas[1], r"^spec tests/mutantes/b\.json [0-9]+ s$")

    def test_timeout_do_job_e_matriz_ficam(self):
        job = self.job()
        self.assertIn("    timeout-minutes: 60\n", job)
        self.assertIn("        parte: [1, 2, 3, 4]\n", job)


if __name__ == "__main__":
    unittest.main()
