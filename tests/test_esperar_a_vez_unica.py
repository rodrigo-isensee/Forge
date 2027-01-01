"""E1.3080 (I-274 A3): o `bin/forge-testes` pede a vez pela função única `bin/forge_semaforo.esperar_a_vez`, a mesma do
`bin/forge-mutante`, com o cwd no próprio clone; a política dele segue a de antes: a rodada segue sempre, e só o prazo vencido ou
a falha ao chamar o hook avisam.

Cada teste roda o `bin/forge-testes` de verdade num repositório descartável em que o `bin/forge_semaforo.py` é um espião: grava
com que pastas foi chamado e devolve a `Vez` que o teste manda. Classe do defeito: a cópia da espera no `forge-testes`, que
deixa as duas ferramentas divergirem (o espião não é chamado), ou a política sem a vez trocada (aviso a mais ou a menos).
Ambiente de lista positiva sobre `sem_git_herdado`, sem FORGE_* herdado (AR-3, AR-4).
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="t",
                           GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
ALVO = "bin/forge-" + "sugerir"  # montado: o mapa de testes não lê este arquivo como dono do script
ESPIAO = ("import json, os, pathlib\nfrom collections import namedtuple\n"
          "Vez = namedtuple('Vez', 'estado causa')\nCAUSA_PRAZO = 'passou do prazo ou falhou'\n\n\n"
          "def esperar_a_vez(plugin, pasta):\n"
          "    pathlib.Path(pasta, 'espiao.json').write_text(json.dumps(dict(plugin=str(plugin), pasta=str(pasta), cwd=os.getcwd())))\n"
          "    return Vez(*VEZ)\n")
TESTE = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n"
AVISO = "semáforo da máquina passou do teto ou falhou; a rodada segue sem a vez."
COBRE = ("hooks/pesado.py",)  # o que a varredura lê e o mapa do forge-testes não liga a este teste
NOME = "esperar_a_vez"
UNICA = "bin/forge_semaforo.py: definição"


class EsperarAVezUnica(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name).resolve()
        self.repo = base / "repo"
        for pasta in ("bin", "hooks", "tests"):
            (self.repo / pasta).mkdir(parents=True)
        for nome in ("forge-testes", "forge_apoio_testes.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        copiar_forge_check(self.repo / "bin")
        self.env = dict(AMBIENTE, HOME=str(base / "home"), FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base))
        (self.repo / ".gitignore").write_text("espiao.json\n__pycache__/\n.forge/\n")
        self.escrever("bin/forge_semaforo.py", ESPIAO.replace("VEZ", repr(("pega", ""))))
        self.escrever(ALVO, "x = 1\n")
        for args in (("init", "-q", "-b", "melhoria/x"), ("add", "-A"), ("commit", "-q", "-m", "base"),
                     ("update-ref", "refs/remotes/origin/develop", "HEAD")):
            subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True, check=True)

    def escrever(self, nome, texto):
        (self.repo / nome).write_text(texto)

    def rodar(self, vez):
        self.escrever("bin/forge_semaforo.py", ESPIAO.replace("VEZ", repr(vez)))
        self.escrever(ALVO, "x = 2\n")
        self.escrever("tests/test_sugerir.py", TESTE)
        return subprocess.run([sys.executable, "-I", "bin/forge-testes", "--afetados", "--", ALVO], cwd=self.repo,
                              env=self.env, capture_output=True, text=True, timeout=120)

    def chamada(self):
        arquivo = self.repo / "espiao.json"
        self.assertTrue(arquivo.exists(), "o forge-testes não pediu a vez pela função única de bin/forge_semaforo.py")
        return json.loads(arquivo.read_text())

    def test_pede_a_vez_pela_funcao_unica_com_o_cwd_no_clone(self):
        r = self.rodar(("pega", ""))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        chamada = self.chamada()
        self.assertEqual({Path(chamada["plugin"]), Path(chamada["pasta"])}, {self.repo})
        self.assertNotIn(AVISO, r.stderr)

    def test_prazo_vencido_avisa_e_a_rodada_segue(self):
        r = self.rodar(("sem_vez", "passou do prazo ou falhou"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.chamada()
        self.assertIn(AVISO, r.stderr)

    def test_rc_do_hook_sem_a_vez_segue_calado(self):
        r = self.rodar(("sem_vez", "saiu 3"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.chamada()
        self.assertNotIn(AVISO, r.stderr)

    def test_uma_so_definicao_da_espera_nos_bin(self):
        """Medida do cartão: em todo o Python de bin/ e hooks/, o nome só nasce uma vez, no módulo, e ninguém lhe dá apelido."""
        lidos, achadas = varrer(RAIZ)
        self.assertLessEqual({"bin/forge-testes", "bin/forge_semaforo.py", "hooks/pesado.py"}, lidos)
        self.assertGreaterEqual(len(lidos), 60, "a varredura deixou de ler parte de bin/ ou de hooks/")
        self.assertEqual(achadas, [UNICA])

    def test_a_varredura_acusa_a_segunda_definicao_e_o_apelido(self):
        """SEMAFORO-ALIAS-SEM-TESTE: cada forma plantada em pasta descartável, em bin/ (sem extensão) e em hooks/."""
        formas = {"def esperar_a_vez(p, q):\n    pass\n": "definição", "async def esperar_a_vez(p, q):\n    pass\n": "definição",
                  "class C:\n    def esperar_a_vez(self):\n        pass\n": "definição",
                  "from forge_semaforo import esperar_a_vez as pedir\n": "apelido",
                  "from outro import pedir as esperar_a_vez\n": "apelido",
                  "import outro as esperar_a_vez\n": "apelido", "esperar_a_vez = lambda p, q: None\n": "atribuição",
                  "pedir = semaforo.esperar_a_vez\n": "atribuição", "pedir: object = semaforo.esperar_a_vez\n": "atribuição",
                  "semaforo.esperar_a_vez = pedir\n": "atribuição", "print(pedir := semaforo.esperar_a_vez)\n": "atribuição"}
        for nome in ("bin/forge-plantado", "hooks/sub/plantado.py"):
            for forma, tipo in formas.items():
                with self.subTest(nome=nome, forma=forma):
                    self.assertEqual(self.plantar(nome, forma), sorted([UNICA, f"{nome}: {tipo}"]))

    def test_a_varredura_nao_acusa_o_uso_da_funcao_unica(self):
        for uso in ("vez = semaforo.esperar_a_vez(p, q)\n", "from forge_semaforo import esperar_a_vez\n", "# def esperar_a_vez(\n"):
            with self.subTest(uso=uso):
                self.assertEqual(self.plantar("hooks/plantado.py", uso), [UNICA])

    def plantar(self, nome, texto):
        """Cópia descartável: o módulo de verdade e um arquivo com `texto`; devolve o que a varredura acha."""
        with tempfile.TemporaryDirectory(dir=self._tmp.name) as pasta:
            arquivo = Path(pasta, nome)
            for destino in (Path(pasta, "bin"), Path(pasta, "hooks"), arquivo.parent):
                destino.mkdir(parents=True, exist_ok=True)
            shutil.copy(RAIZ / "bin" / "forge_semaforo.py", Path(pasta, "bin"))
            arquivo.write_text("#!/usr/bin/env python3\n" + texto, encoding="utf-8")
            lidos, achadas = varrer(pasta)
            self.assertIn(nome, lidos)
            return achadas


def varrer(raiz):
    """(arquivos Python lidos, "<arquivo>: <tipo>" de cada nascimento ou apelido de NOME) em bin/ e hooks/ de `raiz`."""
    lidos, achadas = set(), []
    for arquivo in sorted(a for pasta in ("bin", "hooks") for a in Path(raiz, pasta).rglob("*") if a.is_file()):
        dados = arquivo.read_bytes()
        if arquivo.suffix != ".py" and not re.match(rb"#!.*python", dados):
            continue
        nome = arquivo.relative_to(raiz).as_posix()
        lidos.add(nome)
        if NOME.encode() in dados:  # sem o nome no texto não há o que achar, e o ast do forge-check é caro
            achadas += [f"{nome}: {tipo}" for no in ast.walk(ast.parse(dados)) if (tipo := nascimento(no))]
    return lidos, sorted(achadas)


def nascimento(no):
    """O tipo do nó que cria NOME ou lhe dá outro nome; None no uso comum (chamada, import sem apelido)."""
    if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return "definição" if no.name == NOME else None
    if isinstance(no, ast.alias):
        return "apelido" if no.asname and NOME in (no.name, no.asname) else None
    if isinstance(no, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
        alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
        return "atribuição" if any(getattr(n, "id", getattr(n, "attr", None)) == NOME for n in (*alvos, no.value)) else None
    return None


if __name__ == "__main__":
    unittest.main()
