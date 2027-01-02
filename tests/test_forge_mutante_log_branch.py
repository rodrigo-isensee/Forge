"""MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES (v049 E1.688): com `--log`, o `forge-mutante` grava a rodada no log de prova
`$TMPDIR/forge-mutantes-<branch sanitizada>.log` (`head=<sha40>`, `branch=<branch>`, a saída e `rc=<n>`), no formato que o
`forge-check entrega --mutantes` lê. Dois itens com o mesmo TMPDIR gravam logs distintos; o log de outra branch com o mesmo
nome sanitizado, o link simbólico e o HEAD sem branch recusam antes de rodar. Biblioteca padrão; subprocesso com `python -I`
e ambiente limpo."""
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
CHECK = FERRAMENTA.parent / "forge-check"
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
         "    def test_borda(self):\n        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "x", "mutantes": [{"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100",
                                     "testes": ["tests.test_lib.T.test_borda"]}]}




def carregar(caminho, nome):
    carregador = importlib.machinery.SourceFileLoader(nome, str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, carregador))
    carregador.exec_module(modulo)
    return modulo


class LogPorBranch(unittest.TestCase):

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.base = Path(self._t.name)
        self.tmp = self.base / "tmp"
        self.tmp.mkdir()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.base), "LC_ALL": "C.UTF-8",
                    "TMPDIR": str(self.tmp), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.spec = self.base / "spec.json"
        self.spec.write_text(json.dumps(SPEC), encoding="utf-8")

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def repo(self, nome, branch, texto=LIB):
        pasta = self.base / nome
        (pasta / "tests").mkdir(parents=True)
        (pasta / "lib.py").write_text(texto, encoding="utf-8")
        (pasta / "tests" / "test_lib.py").write_text(TESTE, encoding="utf-8")
        (pasta / ".gitignore").write_text(".forge\n", encoding="utf-8")
        self.git(pasta, "init", "-q", "-b", branch)
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-qm", "c")
        return pasta

    def rodar(self, pasta, *extra, outras=()):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), str(self.spec), *outras, "--log", *extra], cwd=pasta,
                              env=self.env, capture_output=True, text=True, timeout=300)

    def test_dois_itens_com_o_mesmo_tmpdir_gravam_logs_distintos_cada_um_com_a_sua_prova(self):
        a = self.repo("a", "melhoria/item-a")
        b = self.repo("b", "melhoria/item-b", LIB + "\n# outro item\n")
        for pasta in (a, b):
            r = self.rodar(pasta)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for pasta, branch, nome in ((a, "melhoria/item-a", "melhoria-item-a"), (b, "melhoria/item-b", "melhoria-item-b")):
            with self.subTest(branch=branch):
                head = self.git(pasta, "rev-parse", "HEAD")
                linhas = (self.tmp / f"forge-mutantes-{nome}.log").read_text(encoding="utf-8").splitlines()
                self.assertEqual(linhas[:2], [f"head={head}", f"branch={branch}"])
                self.assertEqual(linhas[-1], "rc=0")
                self.assertIn(f"forge-mutante: pedido=x rev={head[:12]} ", "\n".join(linhas))
                self.assertIn("M1 · morreu · lib.py:2", linhas)
        self.assertNotEqual(self.git(a, "rev-parse", "HEAD"), self.git(b, "rev-parse", "HEAD"))

    def test_log_de_outra_branch_com_o_mesmo_nome_sanitizado_recusa_e_fica_intacto(self):
        self.assertEqual(self.rodar(self.repo("a", "melhoria/a-b")).returncode, 0)
        log = self.tmp / "forge-mutantes-melhoria-a-b.log"
        antes = log.read_text(encoding="utf-8")
        r = self.rodar(self.repo("b", "melhoria-a/b"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("não é da branch melhoria-a/b (2.ª linha: 'branch=melhoria/a-b')", r.stderr)
        self.assertNotIn("forge-mutante: pedido=", r.stdout)
        self.assertEqual(log.read_text(encoding="utf-8"), antes)

    def test_head_sem_branch_recusa_sem_rodar_nem_gravar(self):
        pasta = self.repo("a", "melhoria/a")
        self.git(pasta, "checkout", "-q", "--detach")
        r = self.rodar(pasta)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("sem branch", r.stderr)
        self.assertNotIn("forge-mutante: pedido=", r.stdout)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), [])

    def test_link_simbolico_no_lugar_do_log_recusa_e_nao_escreve_no_alvo(self):
        alvo = self.base / "alvo.txt"
        alvo.write_text("intacto\n", encoding="utf-8")
        (self.tmp / "forge-mutantes-melhoria-a.log").symlink_to(alvo)
        r = self.rodar(self.repo("a", "melhoria/a"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("log de prova ilegível", r.stderr)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "intacto\n")

    def test_sem_log_a_rodada_nao_grava_log_de_prova(self):
        pasta = self.repo("a", "melhoria/a")
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), str(self.spec)], cwd=pasta, env=self.env,
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), [])

    def test_log_sem_spec_recusa(self):
        pasta = self.repo("a", "melhoria/a")
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--cobertura", "--base", "HEAD", "--log"], cwd=pasta,
                           env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--log vem com SPEC", r.stderr)

    def test_gravar_o_log_nao_segue_link_simbolico_criado_depois_da_conferencia(self):
        modulo = carregar(FERRAMENTA, "forge_mutante_log")
        alvo, link = self.base / "alvo.txt", self.tmp / "forge-mutantes-melhoria-a.log"
        alvo.write_text("", encoding="utf-8")  # vazio: a reconferência da 2.ª linha (A3) não o recusaria
        link.symlink_to(alvo)
        erro = io.StringIO()
        with unittest.mock.patch("sys.stderr", erro):
            self.assertEqual(modulo.com_log(link, "melhoria/a", "0" * 40, "", lambda: 0), 2)
        self.assertIn("log de prova ilegível", erro.getvalue())
        self.assertEqual(alvo.read_text(encoding="utf-8"), "")

    def test_ids_com_log_deixa_a_rodada_parcial_no_log_e_a_entrega_recusa(self):
        """Sonda S1 da revisão de segurança (f0ce563 A1): o `só os ids:` vai ao log, e o `forge-check` vê a rodada parcial."""
        spec = {"pedido": "x", "mutantes": [SPEC["mutantes"][0], {**SPEC["mutantes"][0], "id": "M2", "de": "return 0",
                                                                   "para": "return 1"}]}
        self.spec.write_text(json.dumps(spec), encoding="utf-8")
        pasta = self.repo("a", "melhoria/a")
        r = self.rodar(pasta, "--ids", "M1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = self.tmp / "forge-mutantes-melhoria-a.log"
        self.assertIn("só os ids: M1", log.read_text(encoding="utf-8").splitlines())
        specs = {hashlib.sha256(self.spec.read_bytes()).hexdigest(): ("x", "spec.json")}
        motivo = carregar(CHECK, "forge_check_log").motivo_da_prova(str(log), self.git(pasta, "rev-parse", "HEAD"),
                                                                    "mutantes", specs)
        self.assertEqual(motivo, "rodada parcial (`só os ids:`): a prova é a spec inteira")

    def test_o_log_de_cada_forma_que_a_ferramenta_grava_serve_a_entrega(self):
        """E900.1720: duas specs de pedidos diferentes, com o mesmo id, e todas as formas de resultado, gravadas pelo
        `forge-mutante --log` de verdade: a entrega aceita o log inteiro e recusa o log sem qualquer uma das linhas."""
        m1 = {**SPEC["mutantes"][0], "de": "x > 10 or x > 10.5"}
        m5 = {**m1, "id": "M5", "de": ["x > 10 or", "x > 10.5"], "para": ["x > 99 or", "x > 99.5"]}
        porque = "a troca não muda o resultado do teste"
        outra = self.base / "outra.json"
        grupos = ((self.spec, "x", [
            m1, {**m1, "id": "M2", "de": "def limite(x):", "para": "def outro(x):"},
            {**m1, "id": "M3", "de": "return 0", "para": "return 1", "equivalente": porque},
            {k: v for k, v in {**m1, "id": "M4", "equivalente": porque}.items() if k != "testes"}]),
            (outra, "y", [m1, m5]))
        for arquivo, pedido, mutantes in grupos:
            arquivo.write_text(json.dumps({"pedido": pedido, "mutantes": mutantes}), encoding="utf-8")
        pasta = self.repo("a", "melhoria/a", LIB.replace("x > 10", "x > 10 or x > 10.5"))
        r = self.rodar(pasta, outras=[str(outra)])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = self.tmp / "forge-mutantes-melhoria-a.log"
        linhas = log.read_text(encoding="utf-8").splitlines()
        resultados = [n for n, linha in enumerate(linhas) if " · " in linha]
        self.assertEqual([linhas[n].split(" · (erro)")[0] for n in resultados], [
            "M1 · morreu · lib.py:2", "M2 · morreu · lib.py:1", "M3 · equivalente · lib.py:4", f"equivalente: M4 · {porque}",
            "M1 · morreu · lib.py:2", "M5 · morreu · lib.py:2 (par com lib.py:2)"])
        self.assertIn("(erro)", linhas[resultados[1]])
        specs = {hashlib.sha256(arquivo.read_bytes()).hexdigest(): (pedido, arquivo.name, [m["id"] for m in mutantes])
                 for arquivo, pedido, mutantes in grupos}
        motivo, head = carregar(CHECK, "forge_check_log_formas").motivo_da_prova, self.git(pasta, "rev-parse", "HEAD")
        self.assertIsNone(motivo(str(log), head, "mutantes", specs))
        for n, falta in zip(resultados, ("M1 de spec.json", "M2 de spec.json", "M3 de spec.json", "M4 de spec.json",
                                         "M1 de outra.json", "M5 de outra.json")):
            with self.subTest(falta=falta):
                log.write_text("\n".join(linhas[:n] + linhas[n + 1:]) + "\n", encoding="utf-8")
                self.assertEqual(motivo(str(log), head, "mutantes", specs),
                                 f"falta a linha de resultado do mutante na rodada da spec ({falta})")

    def test_base_com_log_deixa_a_rodada_dirigida_no_log(self):
        """A2 da revisão de segurança (f0ce563): o `base= mb= rev=` do `--base` vai ao log de prova."""
        pasta = self.repo("a", "melhoria/a")
        base = self.git(pasta, "rev-parse", "HEAD")
        (pasta / "lib.py").write_text(LIB + "\n# mudou\n", encoding="utf-8")
        self.git(pasta, "commit", "-qam", "d")
        r = self.rodar(pasta, "--base", base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = (self.tmp / "forge-mutantes-melhoria-a.log").read_text(encoding="utf-8").splitlines()
        head = self.git(pasta, "rev-parse", "HEAD")
        self.assertEqual(linhas[:3], [f"head={head}", "branch=melhoria/a", f"base={base} mb={base} rev={head}"])

    def test_base_num_commit_da_branch_deixa_o_sobrevivente_fora_e_a_entrega_recusa(self):
        """Sonda S2 da revisão de segurança (fb4d97f, E1.781): o `--base` num commit da branch depois da spec deixa o mutante
        sobrevivente `fora do diff:` com rc=0; a entrega recusa o log como recusa a rodada parcial do `--ids`."""
        spec = {"pedido": "x", "mutantes": [SPEC["mutantes"][0], {**SPEC["mutantes"][0], "id": "M2", "arquivo": "lib2.py",
                                                                   "de": "return x", "para": "return x + 1"}]}
        self.spec.write_text(json.dumps(spec), encoding="utf-8")
        pasta = self.repo("a", "melhoria/a")
        (pasta / "lib2.py").write_text("def f(x):\n    return x\n", encoding="utf-8")
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-qm", "lib2")
        base = self.git(pasta, "rev-parse", "HEAD")
        (pasta / "lib.py").write_text(LIB + "\n# mudou\n", encoding="utf-8")
        self.git(pasta, "commit", "-qam", "d")
        r = self.rodar(pasta, "--base", base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = self.tmp / "forge-mutantes-melhoria-a.log"
        self.assertIn("fora do diff: M2 · lib2.py", log.read_text(encoding="utf-8").splitlines())
        specs = {hashlib.sha256(self.spec.read_bytes()).hexdigest(): ("x", "spec.json")}
        motivo = carregar(CHECK, "forge_check_log").motivo_da_prova(str(log), self.git(pasta, "rev-parse", "HEAD"),
                                                                    "mutantes", specs)
        self.assertEqual(motivo, "rodada dirigida (`--base`): a prova é a spec inteira")
        r = self.rodar(pasta)  # a spec inteira, sem --base: o sobrevivente aparece e a rodada falha
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_base_que_corta_o_teste_vermelho_sai_verde_e_a_entrega_recusa(self):
        """Sonda S3 da revisão de segurança (e5599ba, E1.781): o `--base` num commit da branch depois da spec, com o arquivo do
        mutante retocado, não imprime `fora do diff:` mas corta o teste vermelho sem a troca (`testes fora dos módulos do
        diff:`); a rodada sai rc=0 e a entrega recusa o log por ser dirigida. A spec inteira dá controle vermelho. O caso da
        sonda, o equivalente falso, já não sai verde (v052 E900.956, tests/test_mutante_diz_a_verdade.py)."""
        pasta = self.base / "s3"
        (pasta / "tests" / "mutantes").mkdir(parents=True)
        (pasta / "bin").mkdir()
        (pasta / "bin" / "lim.py").write_text(LIB, encoding="utf-8")
        carga = ("import importlib.util, unittest\nfrom pathlib import Path\nS = importlib.util.spec_from_file_location(\"lim\", "
                 "Path(__file__).resolve().parent.parent / \"bin\" / \"lim.py\")\nlim = importlib.util.module_from_spec(S)\n"
                 "S.loader.exec_module(lim)\n\n\n")
        (pasta / "tests" / "__init__.py").write_text("", encoding="utf-8")
        (pasta / "tests" / "test_lim.py").write_text(
            carga + "class T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(lim.limite(50), 2)\n", encoding="utf-8")
        (pasta / "tests" / "test_b.py").write_text(
            carga + "class T(unittest.TestCase):\n    def test_b(self):\n        self.assertEqual(lim.limite(11), 9)\n", encoding="utf-8")
        (pasta / "tests" / "test_forge.py").write_text("import unittest\n", encoding="utf-8")
        (pasta / ".gitignore").write_text(".forge\n", encoding="utf-8")
        self.git(pasta, "init", "-q", "-b", "melhoria/s3")
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-qm", "base")
        spec = pasta / "tests" / "mutantes" / "s3.json"
        spec.write_text(json.dumps({"pedido": "x", "mutantes": [{
            "id": "M1", "guarda": "limite", "arquivo": "bin/lim.py", "de": "x > 10", "para": "x >= 60",
            "testes": ["tests.test_lim.T.test_a", "tests.test_b.T.test_b"]}]}), encoding="utf-8")
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-qm", "spec")
        meio = self.git(pasta, "rev-parse", "HEAD")
        (pasta / "bin" / "lim.py").write_text(LIB + "# mudou\n", encoding="utf-8")
        self.git(pasta, "commit", "-qam", "lim")
        head = self.git(pasta, "rev-parse", "HEAD")

        def rodar(*extra):
            return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "tests/mutantes/s3.json", "--log", *extra], cwd=pasta,
                                  env=self.env, capture_output=True, text=True, timeout=300)

        r = rodar("--base", meio)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        log = self.tmp / "forge-mutantes-melhoria-s3.log"
        linhas = log.read_text(encoding="utf-8").splitlines()
        self.assertIn("testes fora dos módulos do diff: M1 · tests.test_b.T.test_b", linhas)
        self.assertFalse(any(linha.startswith("fora do diff: ") for linha in linhas), linhas)
        specs = {hashlib.sha256(spec.read_bytes()).hexdigest(): ("x", "tests/mutantes/s3.json")}
        motivo = carregar(CHECK, "forge_check_log_s3").motivo_da_prova(str(log), head, "mutantes", specs)
        self.assertEqual(motivo, "rodada dirigida (`--base`): a prova é a spec inteira")
        self.assertEqual(rodar().returncode, 2)  # a spec inteira: o teste vermelho roda e o controle o acusa

    def test_gravar_o_log_reconfere_a_branch_e_nao_trunca_o_log_de_outra_criado_depois_da_conferencia(self):
        """A3 da revisão de segurança (f0ce563): o log de outra branch que aparece entre a conferência e a gravação fica."""
        modulo = carregar(FERRAMENTA, "forge_mutante_log")
        log = self.tmp / "forge-mutantes-melhoria-a-b.log"
        outro = "head=" + "1" * 40 + "\nbranch=melhoria-a/b\nrc=0\n"
        log.write_text(outro, encoding="utf-8")
        erro, rodou = io.StringIO(), []
        with unittest.mock.patch("sys.stderr", erro):
            self.assertEqual(modulo.com_log(log, "melhoria/a-b", "0" * 40, "", lambda: rodou.append(1) or 0), 2)
        self.assertIn("não é da branch melhoria/a-b", erro.getvalue())
        self.assertEqual((log.read_text(encoding="utf-8"), rodou), (outro, []))


if __name__ == "__main__":
    unittest.main()
