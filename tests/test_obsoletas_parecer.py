"""OBSOLETAS-PARECER-DE-DEVOPS (v052 E900.17): o envio que so traz o parecer de devops do ramo (docs/devops/<ultimo segmento do
ramo>.md) nao cancela os runs anteriores; codigo e outro documento de docs/devops seguem cancelando. O script do job roda de
verdade com o `gh` falso de test_ci_nao_cancela_parecer."""
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_ci_nao_cancela_parecer as base  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

VELHOS = ["5", "6"]  # os runs anteriores que o gh falso lista e o job pode cancelar


def cancelados(arquivos, ramo="melhoria/x"):
    with tempfile.TemporaryDirectory() as d:
        gh = Path(d, "gh")
        gh.write_text(base.GH_FALSO, encoding="utf-8")
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        saida = Path(d, "cancelados")
        env = {"PATH": f"{d}:{os.environ['PATH']}", "GH_TOKEN": "x", "REPO": "o/r", "HEAD_REF": ramo, "HEAD_SHA": "def",
               "BEFORE": "abc", "ACAO": "synchronize", "RUN_ID": "10", "FALSO_ARQUIVOS": arquivos, "FALSO_CANCELADOS": str(saida)}
        subprocess.run(["bash", "-c", base.script()], env=env, check=True, capture_output=True)
        return saida.read_text().split() if saida.exists() else []


class ParecerDeDevops(unittest.TestCase):
    def test_envio_so_do_parecer_de_devops_do_ramo_nao_cancela(self):
        self.assertEqual(cancelados("docs/devops/x.md\n"), [])
        self.assertEqual(cancelados("docs/devops/v1-abc.md\n", ramo="melhoria/v1-abc"), [])

    def test_parecer_de_devops_junto_dos_outros_pareceres_nao_cancela(self):
        self.assertEqual(cancelados("docs/devops/x.md\ndocs/reviews/x.md\ndocs/qa/x.md\ndocs/security/x.md\n"), [])

    def test_parecer_de_devops_junto_de_codigo_cancela(self):
        self.assertEqual(cancelados("docs/devops/x.md\ntests/x.py\n"), VELHOS)

    def test_outro_documento_de_devops_cancela(self):
        for arquivo in ("docs/devops/release-1.0.0.md", "docs/devops/x.patch", "docs/devops/sub/x.md", "outra/docs/devops/x.md"):
            with self.subTest(arquivo=arquivo):
                self.assertEqual(cancelados(arquivo + "\n"), VELHOS)


if __name__ == "__main__":
    unittest.main()
