"""`forge-mutante --conferir --trecho PATCH` (MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE, v049 E1.1133): o trecho proposto
ao dono para arquivo travado (patch do `git diff`, o formato de `docs/engineering/*.patch`) entra na conferência; as
âncoras (`de`) de toda spec que muta um arquivo do trecho, do diff ou não, são conferidas contra a árvore com o trecho
aplicado (caso real: o trecho do PR 1219 tirava a âncora de M25 a M28 de uma spec antiga, e só o CI acusava)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
LIB = "x = 1\nif x > 100000:\n    x = 2\nif x < -5000:\n    x = 3\n"
TRAVADO = "y = 1\nif y != 77777:\n    y = 2\n"


def spec(pedido, *mutantes):
    return json.dumps({"pedido": pedido, "mutantes": [
        {"id": i, "guarda": "limite", "arquivo": a, "de": de, "para": "if False:", "testes": ["tests.test_lib.T.t"]}
        for i, a, de in mutantes]})


class TrechoDoDono(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.raiz = Path(self._t.name)
        self.dir = self.raiz / "repo"
        self.dir.mkdir()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz),
                                   "LANG": "C.UTF-8", "TMPDIR": str(self.raiz), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.git("init", "-q", "-b", "develop")
        self.salvar({"lib.py": LIB, "hooks/travado.py": TRAVADO,
                     "tests/mutantes/velha.json": spec("velha", ("M25", "hooks/travado.py", "if y != 77777:")),
                     "tests/mutantes/outra.json": spec("outra", ("M1", "lib.py", "if x < -5000:"))})
        self.base = self.git("rev-parse", "HEAD").strip()
        self.salvar({"tests/mutantes/nova.json": spec("nova", ("M1", "lib.py", "if x > 100000:"))})  # o diff do PR

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True,
                              check=True).stdout

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")

    def salvar(self, arquivos):
        self.escrever(arquivos)
        self.git("add", "-A")
        self.git("commit", "-qm", "c")

    def trecho(self, arquivos):
        """O patch do dono: a mudança feita na árvore, guardada fora do repositório e desfeita."""
        self.escrever(arquivos)
        self.git("add", "-A")
        caminho = self.raiz / "trecho.patch"
        caminho.write_text(self.git("diff", "--cached", "HEAD"), encoding="utf-8")
        self.git("reset", "-q", "--hard", "HEAD")
        return str(caminho)

    def conferir(self, *args):
        """A saída sem a linha `base= mb= rev=` que o modo --base imprime antes de conferir."""
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--conferir", *args], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=120)
        r.stdout = "".join(x for x in r.stdout.splitlines(keepends=True) if not x.startswith("base="))
        return r

    def test_trecho_que_apaga_a_ancora_de_spec_fora_do_diff_sai_1_nos_tres_modos(self):  # o 1219: M25 a M28
        patch = self.trecho({"hooks/travado.py": TRAVADO.replace("77777", "88888")})
        for modo in (("--base", self.base), ("--base", self.base, "--rev", "HEAD"), ("--todas",)):
            with self.subTest(modo):
                self.assertEqual(self.conferir(*modo).returncode, 0)  # sem o trecho, tudo no lugar
                r = self.conferir(*modo, "--trecho", patch)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertEqual(r.stdout, "tests/mutantes/velha.json: M25 · o trecho aparece 0 vezes em "
                                           "hooks/travado.py (precisa de uma) · 'if y != 77777:'\n")

    def test_trecho_que_leva_a_spec_junto_sai_0_e_a_spec_nova_do_trecho_e_conferida(self):
        patch = self.trecho({"hooks/travado.py": TRAVADO.replace("77777", "88888"),
                             "tests/mutantes/velha.json": spec("velha", ("M25", "hooks/travado.py", "if y != 88888:"))})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "conferidas: o trecho de cada spec do diff está no lugar\n")
        patch = self.trecho({"tests/mutantes/dono.json": spec("dono", ("M1", "lib.py", "if x > 99:"))})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/dono.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_spec_de_arquivo_que_o_trecho_nao_toca_fica_fora_do_base(self):
        self.salvar({"lib.py": LIB.replace("-5000", "-5001")})  # a `outra`, fora do diff, envelheceu: é do --todas
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("outra.json", r.stdout)

    def test_isenta_de_spec_fora_do_diff_fica_fora_e_a_do_diff_segue_conferida(self):
        velha = json.loads(spec("velha", ("M25", "hooks/travado.py", "if y != 77777:")))
        velha["isentas"] = [{"arquivo": "hooks/travado.py", "trecho": "y != 77777", "linha_base": 40,
                             "motivo": "a linha_base é de outro pedido, de outra base"}]
        self.git("reset", "-q", "--hard", self.base)
        self.salvar({"tests/mutantes/velha.json": json.dumps(velha)})
        base = self.git("rev-parse", "HEAD").strip()
        self.salvar({"tests/mutantes/nova.json": spec("nova", ("M1", "lib.py", "if x > 100000:"))})
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        r = self.conferir("--base", base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.salvar({"tests/mutantes/velha.json": json.dumps({**velha, "pedido": "velha2"})})  # agora no diff
        r = self.conferir("--base", base, "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/velha.json: isenta 1 · linha_base 40 de hooks/travado.py", r.stdout)

    def test_com_rev_as_specs_do_trecho_vem_do_commit_e_sem_rev_da_arvore(self):
        patch = self.trecho({"hooks/travado.py": TRAVADO.replace("77777", "88888")})
        (self.dir / "tests/mutantes/velha.json").unlink()  # só na árvore; o commit ainda a tem
        r = self.conferir("--base", self.base, "--rev", "HEAD", "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/velha.json: M25 · o trecho aparece 0 vezes", r.stdout)
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_trecho_que_apaga_uma_spec_tira_ela_da_conferencia(self):
        (self.dir / "tests/mutantes/velha.json").unlink()
        patch = self.trecho({"hooks/travado.py": TRAVADO.replace("77777", "88888")})
        for modo in (("--todas",), ("--base", self.base)):
            with self.subTest(modo):
                r = self.conferir(*modo, "--trecho", patch)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("velha.json", r.stdout)

    def test_trecho_que_apaga_o_arquivo_ou_poe_link_no_lugar_tira_a_ancora(self):
        fora = self.raiz / "fora.py"
        fora.write_text(TRAVADO, encoding="utf-8")
        (self.dir / "hooks/travado.py").unlink()
        patch_apaga = self.trecho({})
        (self.dir / "hooks/travado.py").unlink()
        os.symlink(fora, self.dir / "hooks/travado.py")
        patch_link = self.trecho({})
        for patch in (patch_apaga, patch_link):
            with self.subTest(patch=Path(patch).read_text(encoding="utf-8")[:60]):
                r = self.conferir("--base", self.base, "--trecho", patch)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("M25 · o trecho aparece 0 vezes em hooks/travado.py", r.stdout)

    def test_trecho_que_nao_aplica_ilegivel_ou_vazio_sai_2_sem_conferir(self):
        velho = self.trecho({"hooks/travado.py": TRAVADO.replace("77777", "88888")})
        self.salvar({"hooks/travado.py": TRAVADO.replace("y = 1", "y = 5")})  # o contexto do patch mudou
        vazio = self.raiz / "vazio.patch"
        vazio.write_text("", encoding="utf-8")
        for patch, motivo in ((velho, "o trecho não aplica"), (str(self.raiz / "nao-existe.patch"), "nao-existe.patch"),
                              (str(vazio), "o trecho não aplica")):
            with self.subTest(patch):
                r = self.conferir("--base", self.base, "--trecho", patch)
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
                self.assertIn(motivo, r.stderr)

    def test_trecho_vem_so_com_conferir(self):
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        for args in (("--trecho", patch), ("tests/mutantes/nova.json", "--trecho", patch),
                     ("--cobertura", "--base", self.base, "--trecho", patch),
                     ("--conferir", "--base", self.base, "tests/mutantes/nova.json", "--trecho", patch),
                     ("--conferir", "--base", self.base, "--cobertura", "--trecho", patch)):
            with self.subTest(args):
                r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=self.dir, env=self.env,
                                   capture_output=True, text=True, timeout=120)
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertIn("--trecho vem com --conferir", r.stderr)


if __name__ == "__main__":
    unittest.main()
