"""M13 e P5: quem dispensa o QA é a classe da entrega, e só ela. Diff só de `.md` comum é classe T (sem QA, sempre com review); `.md` de
controle é classe C e exige os dois. O `forge-check pr` não imprime isenção à parte (ENTREGA-POR-BRANCH-RESTO, v052 E900.886). Sem rede."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from apoio_carregar import carregar  # noqa: E402
from apoio_conferida import gravar_conferida  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ.joinpath("bin", "forge-check")
fc = carregar("forge_check_isencoes", FORGE_CHECK)

REVIEW = ("---\ntipo: review\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {c}\nparecer: aprovado\n"
          "revisor: forge:tech-lead\ndata: 2026-10-12\n---\n# Review\n")


def ambiente_do_git():
    """Sem GIT_* herdado (um hook do git exporta GIT_DIR) e sem config global ou de sistema: o git só vê o repositório temporário."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return sem_manutencao(env)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True, env=ambiente_do_git()).stdout.strip()


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-isencoes-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        git("init", "-q", "-b", "develop", cwd=self.tmp)
        git("config", "user.email", "t@example.com", cwd=self.tmp)
        git("config", "user.name", "Teste", cwd=self.tmp)
        self.commitar({"README.md": "x\n", "src/app.py": "v1\n"}, "base")
        git("switch", "-q", "-c", "melhoria/x", cwd=self.tmp)

    def commitar(self, arquivos, mensagem):
        for rel, texto in arquivos.items():
            arq = self.tmp / rel
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(texto, encoding="utf-8")
        git("add", "-A", cwd=self.tmp)
        git("commit", "-q", "-m", mensagem, cwd=self.tmp)
        return git("rev-parse", "HEAD", cwd=self.tmp)

    def entrega(self, arquivos, com_review=True):
        head = self.commitar(arquivos, "entrega")
        if com_review:
            self.commitar({"docs/reviews/p1.md": REVIEW.format(c=head)}, "review")

    def pr(self, conferir=True, base=("--base", "develop")):
        if conferir:  # E7: a conferida do head (o teste é da classe); sem parecer nenhum, o pedido gravado daria o `uso:` (rc 2)
            gravar_conferida(self.tmp / "home", self.tmp, "p1")
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(self.tmp), "pr", "p1", *base],
                           capture_output=True, text=True, env=dict(os.environ, HOME=str(self.tmp / "home")), timeout=60)
        return r.returncode, r.stdout, r.stderr


class QaPelaClasse(unittest.TestCase):
    def exigidos(self, *nomes):
        classe = fc.classe_das_mudancas([fc.Mudanca(n) for n in nomes], fc.carregar_catraca(), lambda _: (21, False))[0]
        return fc.pareceres_exigidos(classe, False, [])

    def test_so_o_md_comum_dispensa_o_qa(self):
        self.assertEqual(self.exigidos("docs/x.md", "README.md"), ["review"])
        for controle in ("agents/x.md", "skills/a/SKILL.md", "stacks/s/agents/x.md", "stacks/s/skills/y/SKILL.md", "docs/regras/R-X.md",
                         "stacks/s/seguranca.md", "stacks/s/pronto.md", "templates/projeto/README.md", "templates/projeto/docs/x.md",
                         "CLAUDE.md", ".claude/CLAUDE.md", "hooks/LEIAME.md"):
            with self.subTest(controle=controle):
                self.assertIn("qa", self.exigidos("docs/x.md", controle))
        self.assertIn("qa", self.exigidos("docs/x.md", "src/a.py"))
        self.assertEqual(self.exigidos("stacks/s/README.md", "docs/guia/CLAUDE-notas.md"), ["review"])
        self.assertIn("qa", self.exigidos())


class PrPelaClasse(Repo):
    def test_md_comum_com_review_e_sem_qa_passa(self):
        self.entrega({"docs/x.md": "# x\n"})
        rc, saida, erro = self.pr()
        self.assertEqual(rc, 0, saida)
        self.assertIn("pr: classe T (só documentação", erro)
        self.assertNotIn("isento de QA", erro)

    def test_md_comum_sem_review_reprova_pela_r_review(self):
        self.entrega({"docs/x.md": "# x\n"}, com_review=False)
        rc, saida, _ = self.pr(conferir=False)
        self.assertEqual(rc, 1)
        self.assertIn("review: sem parecer para o pedido `p1` (R-REVIEW)", saida)
        self.assertNotIn("qa: sem parecer", saida)

    def test_md_de_controle_sem_qa_reprova(self):
        for rel in ("agents/x.md", "docs/regras/R-X.md", "stacks/s/seguranca.md", "stacks/s/pronto.md", "templates/projeto/README.md", "CLAUDE.md"):
            with self.subTest(rel=rel):
                self.setUp()
                self.entrega({rel: "# x\n"})
                rc, saida, erro = self.pr()
                self.assertEqual(rc, 1)
                self.assertIn("qa: sem parecer para o pedido `p1` (R-QA)", saida)
                self.assertNotIn("isento de QA", erro)

    def test_md_em_hooks_e_classe_c_e_nunca_isento(self):
        """`hooks/` está fora do MD_DE_CONTROLE e dentro dos controles do Forge: a classe exige o QA, e nada diz o contrário, com
        `--base` ou sem."""
        self.entrega({"hooks/LEIAME.md": "# x\n"})
        for base in (("--base", "develop"), ()):
            with self.subTest(base=base):
                rc, saida, erro = self.pr(base=base)
                self.assertEqual(rc, 1)
                self.assertIn("pr: classe C (", erro)
                self.assertIn("qa: sem parecer para o pedido `p1` (R-QA)", saida)
                self.assertNotIn("isento de QA", saida + erro)

    def test_md_e_codigo_exigem_tudo(self):  # P5: com mais de 20 linhas de código (classe N); até 20, a entrega é T (tests/test_classe_risco.py)
        self.entrega({"docs/x.md": "# x\n", "src/app.py": "".join(f"v{i}\n" for i in range(21))})
        rc, saida, _ = self.pr()
        self.assertEqual(rc, 1)
        self.assertIn("qa: sem parecer", saida)


if __name__ == "__main__":
    unittest.main()
