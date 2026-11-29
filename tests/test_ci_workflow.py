"""CI-SEM-REPETIR (v048 E14.373): o passo `arvore` do ci.yml reaproveita a suíte verde do envio anterior do PR só quando a árvore de
código é a mesma. O `run` do passo é extraído do ci.yml e executado de verdade num repositório descartável, com um `gh` falso que
responde o que a API responderia; árvore igual reaproveita, árvore diferente (ou qualquer guarda faltando) roda a suíte inteira."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

RAIZ = Path(__file__).resolve().parent.parent
CI = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
NOME_DO_PASSO = "      - name: Árvore já provada na develop (SP4; sem prova, a suíte roda inteira)\n"
GH_FALSO = '#!/bin/sh\necho "$2" >> "$FALSO_LOG"\ncase "$2" in\n  *"/jobs"*) echo "$FALSO_VERDES" ;;\n  *) echo "$FALSO_RUN" ;;\nesac\n'


def run_do_passo():
    resto = CI.split(NOME_DO_PASSO, 1)[1]
    corpo = resto.split("        run: |\n", 1)[1]
    linhas = []
    for linha in corpo.splitlines():
        if linha.strip() and not linha.startswith("          "):
            break
        linhas.append(linha[10:])
    return "\n".join(linhas) + "\n"


class ReaproveitaSoComArvoreDeCodigoIgual(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.d = Path(self._t.name)
        self.repo = self.d / "repo"
        (self.d / "bin").mkdir()
        (self.d / "bin" / "gh").write_text(GH_FALSO, encoding="utf-8")
        (self.d / "bin" / "gh").chmod(0o755)
        self.env = {"PATH": f"{self.d / 'bin'}:{os.environ['PATH']}", "HOME": str(self.d), "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        self.repo.mkdir()
        self.git("init", "-q", "-b", "x")
        self.escrever({"scripts/arvore-testada.py": "import sys\nsys.exit(1)\n", "codigo.py": "a = 1\n", "docs/reviews/a.md": "1\n"})
        self.antes = self.commitar()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.repo / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / nome).write_text(texto, encoding="utf-8")

    def commitar(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        return self.git("rev-parse", "HEAD")

    def provada(self, mudar, **troca):
        """Faz o envio que `mudar` descreve, roda o passo e devolve o `provada` que ele escreveu."""
        self.escrever(mudar)
        cabeca = self.commitar()
        saida, resumo = self.d / "saida", self.d / "resumo"
        saida.write_text("", encoding="utf-8")
        env = {**self.env, "GITHUB_OUTPUT": str(saida), "GITHUB_STEP_SUMMARY": str(resumo), "REPO": "o/r", "EVENTO": "pull_request",
               "BASE_REF": "develop", "HEAD_REPO": "o/r", "HEAD_SHA": cabeca, "BASE_SHA": "b" * 40, "ANTES": self.antes,
               "ACAO": "synchronize", "FALSO_RUN": "4242", "FALSO_VERDES": "6", "FALSO_LOG": str(self.d / "gh.log"), "GH_TOKEN": "x"}
        env.update(troca)
        r = subprocess.run(["bash", "-c", run_do_passo()], cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return saida.read_text(encoding="utf-8").strip()

    def test_so_parecer_descricao_e_pedido_reaproveitam(self):
        for alterado in ({"docs/reviews/b.md": "2\n"}, {"docs/qa/q.md": "2\n"}, {"docs/security/s.md": "2\n"},
                         {"docs/devops/d.md": "2\n"}, {"docs/pedidos/v.md": "2\n"}):
            with self.subTest(alterado=list(alterado)):
                self.setUp()
                self.assertEqual(self.provada(alterado), "provada=true")

    def test_arvore_de_codigo_diferente_roda_a_suite_inteira(self):
        for alterado in ({"codigo.py": "a = 2\n"}, {"docs/outro.md": "x\n"}, {".github/workflows/ci.yml": "x\n"},
                         {"docs/reviews/_modelo.md": "m\n", "tests/t.py": "x\n"}, {"docs/pedidos/v.md": "2\n", "docs/roteiro.md": "y\n"}):
            with self.subTest(alterado=list(alterado)):
                self.setUp()
                self.assertEqual(self.provada(alterado), "provada=false")

    def test_cada_guarda_derruba_a_prova(self):
        so_parecer = {"docs/reviews/b.md": "2\n"}
        for troca in ({"EVENTO": "push"}, {"BASE_REF": "homolog"}, {"ACAO": "opened"}, {"HEAD_REPO": "fork/r"}, {"ANTES": ""},
                      {"ANTES": "0" * 40}, {"FALSO_RUN": ""}, {"FALSO_RUN": "4242; true"}, {"FALSO_VERDES": "5"}, {"FALSO_VERDES": "0"},
                      {"FALSO_VERDES": "7"}):
            with self.subTest(troca=troca):
                self.setUp()
                self.assertEqual(self.provada(so_parecer, **troca), "provada=false")

    def test_prova_ja_dada_pelo_script_nao_consulta_o_envio_anterior(self):
        self.escrever({"scripts/arvore-testada.py": "import sys\nsys.exit(0)\n"})
        self.antes = self.commitar()
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=true")
        self.assertFalse((self.d / "gh.log").exists())  # a API nem foi chamada

    def test_pulados_roda_os_testes_que_leem_docs_quando_a_suite_e_reaproveitada(self):
        pulados = CI.split("  pulados-doze:\n", 1)[1].split("\n  bateria-python-tres-quatorze:", 1)[0]
        passo = pulados.split("      - name: Testes que leem docs", 1)[1].split("      - name:", 1)[0]
        self.assertIn("if: needs.arvore.outputs.provada == 'true' && github.event_name == 'pull_request' && github.base_ref == 'develop'", passo)
        self.assertIn("tests.test_forge.Neutralidade", passo)


if __name__ == "__main__":
    unittest.main()
