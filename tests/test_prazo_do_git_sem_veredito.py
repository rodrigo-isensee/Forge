"""v052 E900.331: o prazo do git estourado ao resolver a base ou o head é falta de veredito (uma linha no stderr e saída 2),
no `forge-testes --vermelho` e no `forge-mutante`, e não a saída 1 de "teste que não prova". O estouro é injetado no
`subprocess.run` do comando do git: nenhum teste espera o prazo de verdade.
E900.488: o mesmo nos dois pontos vizinhos, o `rev-parse --show-toplevel` do `main` do `forge-testes` e o `show` do
`specs_fora_do_commit` no `forge-mutante`."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402

COBRE = ("bin/forge-testes", "bin/forge-mutante")
RAIZ = Path(__file__).resolve().parent.parent
# Roda a ferramenta com o comando do git de último argumento `alvo` falhando com `erro`; os outros comandos do git rodam de verdade.
# A ferramenta é compilada do texto do arquivo: o `.pyc` vale por segundo e tamanho, e o do controle servia ao mutante de
# mesmo tamanho gravado no mesmo segundo (o `-I` ignora o `PYTHONPYCACHEPREFIX` do forge-mutante).
MOTORISTA = """
import importlib.machinery, importlib.util, subprocess, sys
caminho, alvo, erro, *argv = sys.argv[1:]
real = subprocess.run
def run(cmd, *args, **kwargs):
    ultimo = str(cmd[-1])
    if ultimo in (alvo, alvo + "^{commit}") or (alvo.startswith(":") and ultimo.endswith(alvo)):
        raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout")) if erro == "prazo" else OSError("injetado")
    return real(cmd, *args, **kwargs)
subprocess.run = run
carregador = importlib.machinery.SourceFileLoader("ferramenta", caminho)
modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("ferramenta", carregador))
exec(compile(carregador.get_source("ferramenta"), caminho, "exec"), modulo.__dict__)
sys.exit(modulo.main(argv))
"""
MOTIVO = "git rev-parse: não rodou (TimeoutExpired)"


class Base(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.repo = Path(pasta.name) / "repo"
        (self.repo / "tests").mkdir(parents=True)
        self.env = sem_manutencao(sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                                                  GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"))
        (self.repo / "tests/test_x.py").write_text("", encoding="utf-8")
        for args in (("init", "-q"), ("add", "tests"), ("commit", "-q", "-m", "um"), ("branch", "base")):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True, env=self.env, capture_output=True)
        self.spec = Path(pasta.name) / "spec.json"
        mutante = {"id": "M1", "guarda": "g", "arquivo": "a.py", "de": "1", "para": "2", "testes": ["tests.test_x"]}
        self.spec.write_text(json.dumps({"pedido": "p", "mutantes": [mutante]}), encoding="utf-8")

    def rodar(self, ferramenta, argv, alvo="", erro="prazo"):
        return subprocess.run([sys.executable, "-I", "-B", "-c", MOTORISTA, str(RAIZ / "bin" / ferramenta), alvo, erro, *argv],
                              cwd=self.repo, env=self.env, capture_output=True, text=True, timeout=60)

    def sem_veredito(self, r, prefixo, motivo=MOTIVO):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(r.stderr.splitlines(), [f"{prefixo}: {motivo}; sem veredito."])


class Carga(Base):
    def test_compilado_velho_de_mesmo_tamanho_e_mtime_nao_vale(self):
        ferramenta = self.repo.parent / "ferramenta"
        ferramenta.write_text("def main(argv):\n    return 2\n", encoding="utf-8")
        compilar = "import importlib.machinery as m, sys; m.SourceFileLoader('ferramenta', sys.argv[1]).get_code('ferramenta')"
        subprocess.run([sys.executable, "-I", "-c", compilar, str(ferramenta)], check=True, timeout=60)
        self.assertTrue(list(ferramenta.parent.glob("__pycache__/ferramenta*.pyc")), "sem compilado o teste não prova nada")
        mtime = ferramenta.stat().st_mtime_ns
        ferramenta.write_text("def main(argv):\n    return 1\n", encoding="utf-8")
        os.utime(ferramenta, ns=(mtime, mtime))
        r = self.rodar(ferramenta, [])
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


class ForgeTestes(Base):
    def test_prazo_na_base_sai_2_com_o_motivo(self):
        self.sem_veredito(self.rodar("forge-testes", ["--vermelho", "base"], alvo="base"), "forge-testes --vermelho")

    def test_prazo_no_head_sai_2_com_o_motivo(self):
        self.sem_veredito(self.rodar("forge-testes", ["--vermelho", "base"], alvo="HEAD"), "forge-testes --vermelho")

    def test_sem_estouro_igual_a_hoje(self):
        r = self.rodar("forge-testes", ["--vermelho", "base"])
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("nada alterado; sem prova.", r.stdout)
        r = self.rodar("forge-testes", ["--vermelho", "nada"])
        self.assertEqual((r.returncode, "base ilegível ('nada')" in r.stderr), (2, True), r.stderr)

    def test_outro_erro_do_git_segue_como_hoje(self):
        r = self.rodar("forge-testes", ["--vermelho", "base"], alvo="base", erro="outro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RuntimeError: git rev-parse: não rodou (OSError)", r.stderr)


    def test_prazo_na_raiz_sai_2_com_o_motivo(self):
        self.sem_veredito(self.rodar("forge-testes", ["--listar"], alvo="--show-toplevel"), "forge-testes")

    def test_outro_erro_e_fora_de_repositorio_na_raiz_como_hoje(self):
        r = self.rodar("forge-testes", ["--listar"], alvo="--show-toplevel", erro="outro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("fora de um repositório git (git rev-parse: não rodou (OSError))", r.stderr)
        self.env["GIT_CEILING_DIRECTORIES"] = str(self.repo.parent.parent)
        self.repo = self.repo.parent
        r = self.rodar("forge-testes", ["--listar"])
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("fora de um repositório git", r.stderr)


class ForgeMutante(Base):
    def test_prazo_na_base_sai_2_com_o_motivo(self):
        argv = [str(self.spec), "--base", "base"]
        self.sem_veredito(self.rodar("forge-mutante", argv, alvo="base"), "forge-mutante")

    def test_prazo_no_head_sai_2_com_o_motivo(self):
        self.sem_veredito(self.rodar("forge-mutante", [str(self.spec)], alvo="HEAD"), "forge-mutante")

    def test_sem_estouro_igual_a_hoje(self):
        for argv, linha in ((["--rev", "nada"], "--rev ilegível ('nada')"), (["--base", "nada"], "--base ilegível ('nada')")):
            r = self.rodar("forge-mutante", [str(self.spec), *argv])
            self.assertEqual((r.returncode, linha in r.stderr), (2, True), r.stderr)

    def test_outro_erro_do_git_segue_como_hoje(self):
        for argv, alvo in (([str(self.spec)], "HEAD"), ([str(self.spec), "--base", "base"], "base")):
            r = self.rodar("forge-mutante", argv, alvo=alvo, erro="outro")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("RuntimeError: git rev-parse: não rodou (OSError)", r.stderr)

    def spec_no_repo(self):
        (self.repo / "spec.json").write_bytes(self.spec.read_bytes())
        return "spec.json"

    def test_prazo_na_leitura_da_spec_no_commit_sai_2_com_o_motivo(self):
        r = self.rodar("forge-mutante", [self.spec_no_repo()], alvo=":spec.json")
        self.sem_veredito(r, "forge-mutante", "git show: não rodou (TimeoutExpired)")

    def test_outro_erro_na_leitura_da_spec_segue_como_hoje(self):
        r = self.rodar("forge-mutante", [self.spec_no_repo()], alvo=":spec.json", erro="outro")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RuntimeError: git show: não rodou (OSError)", r.stderr)


if __name__ == "__main__":
    unittest.main()
