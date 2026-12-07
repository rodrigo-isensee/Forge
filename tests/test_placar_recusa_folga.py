"""PLACAR-RECUSA-SILENCIOSA (v049 E1.848): a spec que o `forge-mutante` recusa sem rodar (rc 2 com `Nada foi executado`
no stderr, folga ou vez) sai como recusada, com a causa limpa, e fica fora de `falhas=` e das colunas do placar."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PLACAR = RAIZ / "scripts" / "placar-mutacao.py"
MUTANTE = RAIZ / "bin" / "forge-mutante"
# Ambiente limpo (AR-4): nada do CI nem do git do usuário; sem a manutenção automática do git (S-9).
AMBIENTE = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent",
                           "LC_ALL": "C.UTF-8", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
# `forge-mutante` falso: devolve o stdout, o stderr e o rc que a spec pede.
FALSO = ("import json, sys\ns = json.load(open(sys.argv[2], encoding='utf-8'))\n"
         "sys.stdout.write(s.get('stdout', ''))\nsys.stderr.write(s.get('stderr', ''))\nsys.exit(s.get('rc', 0))\n")
M = "tests/mutantes/"
FRASE = "Nada foi executado"
FOLGA = f"forge-mutante: sem a vez (carga acima do teto). {FRASE}; tente de novo quando a carga baixar.\n"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


class RecusaPorFolga(unittest.TestCase):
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

    def placar(self, specs):
        self.commit(specs)
        r = subprocess.run([sys.executable, "-I", str(PLACAR), "--desde", "v1", "--versao", "0.49.3"], cwd=self.dir,
                           env=AMBIENTE, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_recusa_por_folga_sai_recusada_com_a_causa_e_fora_de_falhas(self):  # ataque 1 (caía antes)
        saida = self.placar({M + "folga.json": {"rc": 2, "stderr": "pesado: semáforo indisponível\n" + FOLGA}})
        self.assertIn(f"spec: {M}folga.json rc=2 recusa=sem a vez (carga acima do teto). {FRASE}; tente de novo quando "
                      "a carga baixar.\n", saida)
        self.assertEqual(saida.splitlines()[-1], "placar: 0.49.3 mortos=1 sobreviveu=0 equivalente=0 invalido=0 "
                         f"sem-veredito=0 sem-veredito-pulado=0 specs=2 recusadas=1 ({M}folga.json)")

    def test_rc_ou_canal_diferente_continua_falha(self):  # ataques 2 e 3
        casos = {"sem-frase": {"rc": 2, "stderr": "forge-mutante: spec inválida\n"},
                 "rc-1": {"rc": 1, "stderr": FOLGA},
                 "so-stdout": {"rc": 2, "stdout": FOLGA}}
        for nome, spec in casos.items():
            with self.subTest(nome):
                saida = self.placar({M + f"{nome}.json": spec})
                self.assertNotIn("recusa", saida)
                self.assertTrue(saida.splitlines()[-1].endswith(f" specs=2 falhas=1 ({M}{nome}.json)"), saida)
                git(self.dir, "rm", "-q", M + f"{nome}.json")

    def test_causa_sai_numa_linha_sem_controle_e_cortada_em_200(self):  # ataque 4
        stderr = "forge-mutante: \x1b[31msem a vez\x1b[0m\tcarga" + "x" * 10000 + f". {FRASE}.\nsegunda linha\n"
        saida = self.placar({M + "suja.json": {"rc": 2, "stderr": stderr}})
        linha = next(x for x in saida.splitlines() if x.startswith(f"spec: {M}suja.json "))
        causa = linha.split(" recusa=", 1)[1]
        self.assertEqual(len(causa), 200)
        self.assertTrue(causa.isprintable(), repr(causa))
        self.assertTrue(causa.startswith("[31msem a vez [0m carga"), causa)
        self.assertNotIn("segunda linha", saida)

    def test_colunas_somam_so_a_spec_que_rodou(self):  # ataque 5
        saida = self.placar({M + "folga.json": {"rc": 2, "stderr": FOLGA, "stdout": "M9 · sobreviveu · x.py:1\n"}})
        self.assertIn(" mortos=1 sobreviveu=0 ", saida.splitlines()[-1])
        self.assertIn(f"spec: {M}folga.json rc=2 recusa=", saida)
        self.assertNotIn(f"spec: {M}folga.json rc=2 mortos", saida)

    def test_saida_sem_recusa_fica_igual_a_de_antes(self):  # ataque 6
        saida = self.placar({M + "nova.json": {"stdout": "M2 · sobreviveu · x.py:1\n"},
                             M + "quebra.json": {"rc": 1, "stdout": "M3 · morreu · x.py:1\n"}})
        colunas = "equivalente=0 invalido=0 sem-veredito=0 sem-veredito-pulado=0"
        self.assertEqual(saida, f"spec: {M}placar.json rc=0 mortos=1 sobreviveu=0 {colunas}\n"
                                f"spec: {M}nova.json rc=0 mortos=0 sobreviveu=1 {colunas}\n"
                                f"spec: {M}quebra.json rc=1 mortos=1 sobreviveu=0 {colunas}\n"
                                f"placar: 0.49.3 mortos=2 sobreviveu=1 {colunas} specs=3 falhas=1 ({M}quebra.json)\n")

    def test_frase_ecoada_da_spec_invalida_continua_falha(self):  # A1 da segurança: a frase vem do valor da spec
        stderr = ("forge-mutante: spec inválida; nada foi executado.\n"
                  f"  - sem leitor de veredito para o executor '{FRASE}; tente de novo'\n")
        saida = self.placar({M + "eco.json": {"rc": 2, "stderr": stderr}})
        self.assertNotIn("recusa", saida)
        self.assertTrue(saida.splitlines()[-1].endswith(f" specs=2 falhas=1 ({M}eco.json)"), saida)


class SondaS1(unittest.TestCase):
    """Sonda S1 da segurança (v049 E1.848) com o forge-mutante real: a spec inválida que traz a frase no executor sai
    com rc 2 e a frase numa linha `  - <problema>`; a causa_da_recusa a trata como falha (None), não como recusa."""

    def test_spec_invalida_com_a_frase_no_executor_nao_e_recusa(self):
        carga = importlib.util.spec_from_file_location("placar_mutacao", PLACAR)
        placar = importlib.util.module_from_spec(carga)
        carga.loader.exec_module(placar)
        for executor in (FRASE, f"{FRASE}; tente de novo"):
            with self.subTest(executor), tempfile.TemporaryDirectory() as pasta:
                git(pasta, "init", "-q")  # o forge-mutante só roda dentro de um repositório
                spec = Path(pasta) / "s1.json"
                spec.write_text(json.dumps({"pedido": "v049", "executor": executor, "mutantes": []}), encoding="utf-8")
                feito = subprocess.run([sys.executable, "-I", str(MUTANTE), "--", str(spec)], cwd=pasta, env=AMBIENTE,
                                       capture_output=True, text=True)
                self.assertEqual(feito.returncode, 2, feito.stderr)
                self.assertIn(f"executor {executor!r}", feito.stderr)
                self.assertIsNone(placar.causa_da_recusa(feito))


if __name__ == "__main__":
    unittest.main()
