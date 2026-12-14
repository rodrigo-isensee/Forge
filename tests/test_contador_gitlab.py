"""bin/forge-contador sem changelog.d/ (CONTADOR-JUNCOES-GITLAB, v049 E1.1799): conta as junções do GitLab
("Merge branch 'x' into 'develop'", sem #n) e as do GitHub (#n) na primeira linha da ref desde a última marca."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-contador"
AUTOR = ("-c", "user.name=t", "-c", "user.email=t@t")


class RepoFalso(unittest.TestCase):
    """Repositório git temporário com a develop, sem configuração global."""
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name).resolve()
        self.raiz = self.dir / "repo"
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON"))}
                                  | {"HOME": str(self.dir), "GIT_CONFIG_GLOBAL": "/dev/null",
                                     "GIT_CONFIG_SYSTEM": "/dev/null"})
        self.git("init", "-q", "-b", "develop", str(self.raiz), cwd=self.dir)
        self.n = 0

    def git(self, *a, cwd=None):
        return subprocess.run(["git", *a], cwd=cwd or self.raiz, env=self.env, capture_output=True, text=True,
                              check=True)

    def commit(self, msg):
        self.n += 1
        (self.raiz / f"f{self.n}").write_text(msg, encoding="utf-8")
        self.git("add", "-A")
        self.git(*AUTOR, "commit", "-q", "-m", msg)

    def juntar(self, ramo, msg, interno="wip"):
        """Junção --no-ff de um ramo com um commit próprio, com a mensagem dada."""
        atual = self.git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        self.git("switch", "-q", "-c", ramo)
        self.commit(interno)
        self.git("switch", "-q", atual)
        self.git(*AUTOR, "merge", "-q", "--no-ff", "--cleanup=verbatim", "-m", msg, ramo)

    def contar(self):
        r = subprocess.run([sys.executable, "-I", str(BIN), "--raiz", str(self.raiz)], cwd=self.dir, env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout


class JuncoesGitlab(RepoFalso):
    def test_conta_os_dois_formatos_so_depois_da_marca(self):
        self.commit("chore: base")
        self.juntar("antes", "Merge branch 'antes' into 'develop'")
        self.git("tag", "v1.2.0")
        self.juntar("a", "Merge branch 'a' into 'develop'")
        self.juntar("b", "Merge pull request #3 from x/b")
        self.commit("feat: squash do GitHub (#4)")
        self.juntar("feature/c-d", "Merge branch 'feature/c-d' into 'develop'")
        self.assertEqual(self.contar(), "1.2.1: 4 de 20 (develop local, sem origin)\n")

    def test_nao_conta_commit_comum_nem_juncao_para_outra_branch(self):
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.juntar("a", "Merge branch 'a' into 'develop'")
        self.commit("chore: direto, sem junção")
        self.commit("Merge branch 'falso' into 'develop' (texto colado num commit comum)")
        self.juntar("b", "Merge branch 'b' into 'main'")
        self.juntar("c", "Merge branch 'c' into 'develop-velha'")
        self.assertEqual(self.contar(), "1.2.1: 1 de 20 (develop local, sem origin)\n")

    def test_juncao_dentro_do_ramo_nao_conta_de_novo(self):
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.git("switch", "-q", "-c", "longo")
        self.juntar("sub", "Merge branch 'sub' into 'develop'")
        self.git("switch", "-q", "develop")
        self.git(*AUTOR, "merge", "-q", "--no-ff", "-m", "Merge branch 'longo' into 'develop'", "longo")
        self.assertEqual(self.contar(), "1.2.1: 1 de 20 (develop local, sem origin)\n")

    def test_separador_no_assunto_nao_parte_a_juncao_em_duas(self):
        """S1 da segurança: U+2028, \r ou \x1c no assunto não fazem uma junção contar 2."""
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        for i, sep in enumerate(("\u2028", "\r", "\x1c")):
            self.juntar(f"a{i}", f"Merge branch 'a{i}' into 'develop'{sep}Merge branch 'b{i}' into 'develop'")
        self.assertEqual(self.contar(), "1.2.1: 3 de 20 (develop local, sem origin)\n")

    def test_lixo_depois_do_separador_nao_vira_juncao(self):
        """S2 da segurança: o assunto inteiro é a junção; lixo depois de \x1c não some na partição."""
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.juntar("a", "Merge branch 'a' into 'develop'\x1clixo")
        self.assertEqual(self.contar(), "1.2.1: sem contagem de 20 (develop local, sem origin)\n")

    def test_commit_de_um_pai_com_o_assunto_da_juncao_nao_conta(self):
        """S3 da segurança: a junção do GitLab tem dois pais; o commit comum forjado com o assunto exato não conta."""
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        for i in range(3):
            self.commit(f"Merge branch 'f{i}' into 'develop'")
        self.assertEqual(self.contar(), "1.2.1: sem contagem de 20 (develop local, sem origin)\n")

    def test_so_juncoes_do_gitlab_dao_numero_e_nao_sem_contagem(self):
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.juntar("a", "Merge branch 'a' into 'develop'")
        self.commit("chore: direto")
        self.assertEqual(self.contar(), "1.2.1: 1 de 20 (develop local, sem origin)\n")


class PorDiaGitlab(RepoFalso):
    """CONTADOR-POR-DIA-GITLAB (v049 E1.1988): --por-dia conta a junção do GitLab no dia dela, como a contagem
    principal, em vez de mandá-la para fora:."""
    def setUp(self):
        super().setUp()
        self.env |= {"TZ": "UTC", "GIT_COMMITTER_DATE": "2026-12-12T12:00:00+00:00",
                     "GIT_AUTHOR_DATE": "2026-12-12T12:00:00+00:00"}

    def por_dia(self):
        r = subprocess.run([sys.executable, "-I", str(BIN), "--raiz", str(self.raiz), "--por-dia"], cwd=self.dir,
                           env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_juncao_gitlab_e_pr_github_no_mesmo_dia_contam_dois(self):
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.juntar("a", "Merge branch 'a' into 'develop'")
        self.juntar("b", "Merge pull request #3 from x/b")
        linhas = self.por_dia()
        self.assertIn("dia: 2026-12-12 itens=2 prs='a',#3", linhas)
        self.assertEqual([x for x in linhas if x.startswith("fora:")], [])

    def test_commit_de_um_pai_ou_juncao_para_outra_branch_segue_fora(self):
        self.commit("chore: base")
        self.git("tag", "v1.2.0")
        self.commit("Merge branch 'f' into 'develop'")
        self.juntar("m", "Merge branch 'm' into 'main'")
        linhas = self.por_dia()
        self.assertEqual([x for x in linhas if x.startswith("dia:")], [])
        self.assertEqual(len([x for x in linhas if x.startswith("fora:")]), 2, linhas)


if __name__ == "__main__":
    unittest.main()
