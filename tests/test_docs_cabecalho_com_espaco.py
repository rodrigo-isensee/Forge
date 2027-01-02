"""K17 (v052 E900.2066): o documento com espaço antes do `---` do cabeçalho recebe a mesma resposta do `docs` sem caminho e do `docs`
com o caminho dele, nas pastas que aceitam documento livre (docs/security e docs/devops). Sem rede."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FORGE_CHECK = Path(__file__).resolve().parent.parent / "bin" / "forge-check"
CORPO = "---\ntipo: revisao-seguranca\ncontrato: 1\n---\n# nota\n"
PASTAS = ("docs/security", "docs/devops")


class CabecalhoComEspaco(unittest.TestCase):
    def docs(self, pasta, texto):
        """((rc, violações do `docs`), (rc, violações do `docs <caminho>`)) de um projeto só com `<pasta>/nota.md`."""
        ambiente = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}
        with tempfile.TemporaryDirectory() as raiz:
            subprocess.run(["git", "init", "-q", raiz], check=True, env=ambiente, capture_output=True)
            nota = Path(raiz, pasta, "nota.md")
            nota.parent.mkdir(parents=True)
            nota.write_bytes(texto.encode("utf-8"))
            respostas = []
            for args in ((), (f"{pasta}/nota.md",)):
                r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "docs", *args], cwd=raiz, env=ambiente,
                                   capture_output=True, text=True)
                respostas.append((r.returncode, [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(f"{pasta}/nota.md:")]))
        return respostas

    def test_espaco_antes_do_cabecalho_recusa_igual_nas_duas_formas(self):
        casos = {"espaço": " " + CORPO, "tabulação": "\t" + CORPO, "linha em branco": "\n" + CORPO,
                 "carro de retorno": (" " + CORPO).replace("\n", "\r\n"), "sem fechamento": " ---\ntipo: revisao-seguranca\n"}
        for pasta in PASTAS:
            for nome, texto in casos.items():
                with self.subTest(pasta=pasta, caso=nome):
                    todos, dado = self.docs(pasta, texto)
                    self.assertEqual(todos[0], 1)
                    self.assertTrue(todos[1])
                    self.assertEqual(todos, dado)

    def test_documento_livre_segue_ignorado_sem_caminho(self):
        """Sem `---` no começo é documento livre: o `docs` o ignora; só o caminho dado o cobra, como antes."""
        for nome, texto in {"livre": "# postura\n", "livre com espaço": "  # postura\n\n---\n", "vazio": "", "só espaço": " \n"}.items():
            with self.subTest(caso=nome):
                todos, dado = self.docs("docs/security", texto)
                self.assertEqual(todos, (0, []))
                self.assertEqual(dado[0], 1)


if __name__ == "__main__":
    unittest.main()
