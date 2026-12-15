"""PLACAR-RECUSA-SILENCIOSA-E-MARCA-LOCAL, só a duração (v049 E1.2246): o placar cronometra cada rodada do
`forge-mutante` com `time.monotonic()` e escreve no stderr `duracao: <spec> <n> s` (n arredondado para cima; ` recusada`
na spec recusada sem rodar) e, no fim, `duracao: total <n> s specs=<k>`. O stdout não muda e o rc segue 0."""
import contextlib
import importlib.util
import io
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PLACAR = RAIZ / "scripts" / "placar-mutacao.py"
# Ambiente limpo (AR-4): nada do CI nem do git do usuário; sem a manutenção automática do git (S-9).
AMBIENTE = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent",
                           "LC_ALL": "C.UTF-8", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
# `forge-mutante` falso: dorme o `sono` da spec e devolve o stdout, o stderr e o rc que ela pede.
FALSO = ("import json, sys, time\ns = json.load(open(sys.argv[2], encoding='utf-8'))\ntime.sleep(s.get('sono', 0))\n"
         "sys.stdout.write(s.get('stdout', ''))\nsys.stderr.write(s.get('stderr', ''))\nsys.exit(s.get('rc', 0))\n")
M = "tests/mutantes/"
FOLGA = "forge-mutante: sem a vez (carga acima do teto). Nada foi executado; tente de novo quando a carga baixar.\n"
# Toda linha do stderr nasce da spec aceita e de inteiros, nunca do texto do forge-mutante.
LINHA_DE_DURACAO = re.compile(r"duracao: (tests/mutantes/[A-Za-z0-9][A-Za-z0-9._-]*\.json \d+ s( recusada)?"
                              r"|total \d+ s specs=\d+)")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


def duracoes(stderr):
    """{spec ou 'total': (segundos, resto)} das linhas `duracao:`."""
    achadas = re.findall(r"^duracao: (\S+) (\d+) s(.*)$", stderr, re.MULTILINE)
    return {nome: (int(n), resto) for nome, n, resto in achadas}


class Duracao(unittest.TestCase):
    def commit(self, specs):
        for nome, dados in specs.items():
            caminho = self.dir / nome
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(dados if nome == "bin/forge-mutante" else json.dumps(dados), encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.dir = Path(pasta.name)
        git(self.dir, "init", "-q")
        self.commit({"bin/forge-mutante": FALSO, M + "placar.json": {"stdout": "M1 · morreu · x.py:1\n"}})
        git(self.dir, "tag", "v1")

    def placar(self, specs, *args):
        if specs:
            self.commit(specs)
        return subprocess.run([sys.executable, "-I", str(PLACAR), *(args or ("--desde", "v1", "--versao", "0.49.3"))],
                              cwd=self.dir, env=AMBIENTE, capture_output=True, text=True)

    def test_duracao_por_spec_e_total_no_stderr(self):  # ataque 1 (caía antes)
        r = self.placar({M + "um.json": {"sono": 1}, M + "dois.json": {"sono": 2}})
        self.assertEqual(r.returncode, 0, r.stderr)
        d = duracoes(r.stderr)
        # Tolerância de +1 s por spec sob carga; nunca igualdade exata de tempo.
        self.assertIn(d[M + "um.json"][0], (1, 2), r.stderr)
        self.assertIn(d[M + "dois.json"][0], (2, 3), r.stderr)
        self.assertIn(d[M + "placar.json"][0], (0, 1), r.stderr)
        self.assertTrue(3 <= d["total"][0] <= 6, r.stderr)
        self.assertEqual(d["total"][1], " specs=3", r.stderr)
        self.assertNotIn("duracao", r.stdout)

    def test_stdout_igual_ao_de_antes(self):  # ataque 2: a mesma entrada do test_saida_sem_recusa_fica_igual_a_de_antes
        r = self.placar({M + "nova.json": {"stdout": "M2 · sobreviveu · x.py:1\n"},
                         M + "quebra.json": {"rc": 1, "stdout": "M3 · morreu · x.py:1\n"}})
        colunas = "equivalente=0 invalido=0 sem-veredito=0 sem-veredito-pulado=0"
        self.assertEqual(r.stdout, f"spec: {M}placar.json rc=0 mortos=1 sobreviveu=0 {colunas}\n"
                                   f"spec: {M}nova.json rc=0 mortos=0 sobreviveu=1 {colunas}\n"
                                   f"spec: {M}quebra.json rc=1 mortos=1 sobreviveu=0 {colunas}\n"
                                   f"placar: 0.49.3 mortos=2 sobreviveu=1 {colunas} specs=3 falhas=1 ({M}quebra.json)\n")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_recusada_ganha_a_linha_marcada(self):  # ataque 3
        r = self.placar({M + "folga.json": {"rc": 2, "stderr": FOLGA}})
        self.assertIn(f"spec: {M}folga.json rc=2 recusa=", r.stdout)
        self.assertNotIn("falhas=", r.stdout)
        d = duracoes(r.stderr)
        self.assertEqual(d[M + "folga.json"][1], " recusada", r.stderr)
        self.assertEqual(d[M + "placar.json"][1], "", r.stderr)

    def test_falha_tem_a_linha_sem_marca(self):  # ataque 4
        r = self.placar({M + "rc1.json": {"rc": 1, "stderr": FOLGA}})
        self.assertTrue(r.stdout.splitlines()[-1].endswith(f" specs=2 falhas=1 ({M}rc1.json)"), r.stdout)
        self.assertEqual(duracoes(r.stderr)[M + "rc1.json"][1], "", r.stderr)

    def test_stderr_so_traz_spec_aceita_e_inteiros(self):  # ataque 6
        r = self.placar({M + "a\nduracao: x.json": {"stderr": "duracao: injetada 9 s\n"},
                         M + "eco.json": {"stderr": "duracao: injetada 9 s\n", "rc": 1}})
        self.assertIn("recusada: ", r.stdout)
        linhas = r.stderr.splitlines()
        self.assertEqual(len(linhas), 3, r.stderr)  # placar.json, eco.json e o total
        for linha in linhas:
            self.assertRegex(linha, LINHA_DE_DURACAO)
        self.assertNotIn("injetada", r.stderr)

    def test_desde_invalido_e_aviso_sem_duracao_espuria(self):  # ataque 7
        r = self.placar({}, "--desde", "nao-existe")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("duracao:", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        sha = git(self.dir, "rev-parse", "HEAD").strip()
        self.commit({M + "outra.json": {}})
        r = self.placar({}, "--desde", sha, "--versao", "0.49.3")
        self.assertTrue(r.stdout.startswith("aviso: --desde "), r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(sorted(duracoes(r.stderr)), sorted([M + "placar.json", M + "outra.json", "total"]), r.stderr)


class RelogioControlado(unittest.TestCase):
    """O relógio monotônico do módulo é trocado por uma sequência: sem sono e sem depender da carga."""

    def rodar(self, relogio):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        dir_ = Path(pasta.name)
        git(dir_, "init", "-q")
        (dir_ / "bin").mkdir()
        (dir_ / "bin" / "forge-mutante").write_text(FALSO, encoding="utf-8")
        (dir_ / M).mkdir(parents=True)
        (dir_ / M / "placar.json").write_text("{}", encoding="utf-8")
        git(dir_, "add", "-A")
        git(dir_, "commit", "-qm", "c")
        git(dir_, "tag", "v1")
        (dir_ / M / "nova.json").write_text("{}", encoding="utf-8")
        git(dir_, "add", "-A")
        git(dir_, "commit", "-qm", "c")
        carga = importlib.util.spec_from_file_location("placar_mutacao_duracao", PLACAR)
        modulo = importlib.util.module_from_spec(carga)
        carga.loader.exec_module(modulo)
        saida, erro, antes = io.StringIO(), io.StringIO(), Path.cwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(dir_)
        with mock.patch.dict(os.environ, AMBIENTE, clear=True), mock.patch.object(modulo.time, "monotonic", relogio), \
                contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            rc = modulo.main(["--desde", "v1", "--versao", "0.49.3"])
        self.assertEqual(rc, 0, erro.getvalue())
        return duracoes(erro.getvalue())

    def test_relogio_para_tras_da_zero(self):  # ataque 5
        d = self.rodar(itertools.count(1000.0, -10.0).__next__)
        self.assertEqual({k: v[0] for k, v in d.items()}, {M + "placar.json": 0, M + "nova.json": 0, "total": 0})

    def test_fracao_arredonda_para_cima(self):  # ataque 1, sem sono: 0,3 s por rodada sai 1 s; o total, ceil de 0,6
        d = self.rodar(itertools.count(0.0, 0.3).__next__)
        self.assertEqual({k: v[0] for k, v in d.items()}, {M + "placar.json": 1, M + "nova.json": 1, "total": 1})


if __name__ == "__main__":
    unittest.main()
