"""SIMPLIFICA-FECHAR (v052 E900.963): o ensaio (`--dry-run`) do `bin/forge-fechar` para onde a rodada real para, sem gravar nada.

Reaproveita o ambiente de `test_fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos), sem herdar os testes dele.
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

COBRE = ("bin/forge-fechar",)


class Ambiente(base.AmbienteFechar):
    fechar = base.Fechar.fechar

    def foto(self):
        """Refs, índice e arquivos do clone e refs do servidor: o ensaio não muda nada."""
        indice = self.proj / ".git" / "index"
        return (self.git("for-each-ref"), self.git("ls-remote", "origin"), indice.read_bytes(), indice.stat().st_mtime_ns,
                sorted(str(p) for p in self.proj.rglob("*")))

    def ensaio(self, *args, **env):
        antes = self.foto()
        r = self.fechar(*args, "--dry-run", **env)
        self.assertEqual(self.foto(), antes, "o ensaio gravou no clone ou no servidor")
        return r

    def assert_parou(self, r, *trechos):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        for t in trechos:
            self.assertIn(t, r.stderr)
        self.assertFalse([c for c in self.chamadas() if c.startswith(("gh pr create", "gh pr merge"))])


LOCALE = "en_US.utf8"


def faixa_solta():
    """A máquina tem a localidade em que o `é` casa [A-Za-z]? Sem ela não há defeito a provar."""
    r = subprocess.run(["bash", "-c", "[[ é =~ ^[A-Za-z]$ ]]"], env={"PATH": "/usr/bin:/bin", "LC_ALL": LOCALE}, capture_output=True)
    return r.returncode == 0


class FaixaAscii(Ambiente, unittest.TestCase):
    """I2312-0573: as faixas [A-Za-z0-9] e [0-9a-f] só aceitam ASCII, em qualquer localidade."""

    def setUp(self):
        super().setUp()
        for nome in [n for n in self.env if n.startswith("LC_") or n == "LANG"]:
            del self.env[nome]

    @unittest.skipUnless(faixa_solta(), f"sem a localidade {LOCALE} nesta máquina")
    def test_cartao_com_acento_e_recusado_em_qualquer_localidade(self):
        for env in ({"LC_ALL": LOCALE}, {"LANG": LOCALE}, {"LC_COLLATE": LOCALE, "LC_CTYPE": LOCALE}):
            with self.subTest(env=env):
                self.assert_parou(self.ensaio("p1", "--ref", "melhoria/x", "--cartao", "é", **env), "--cartao fora da forma")

    def test_cartao_com_acento_e_recusado_sem_localidade(self):  # vale também onde a máquina não tem a localidade
        self.assert_parou(self.ensaio("p1", "--ref", "melhoria/x", "--cartao", "é"), "--cartao fora da forma")

    def test_o_programa_chamado_herda_a_ordem_do_c_e_a_lingua_do_lc_all(self):
        (self.tmp / "check").write_text('#!/usr/bin/env bash\necho "${LC_ALL-sem} $LANG $LC_COLLATE ${LC_CTYPE-sem}" > "$ESTADO/localidade"\n')
        r = self.ensaio("p1", "--ref", "melhoria/x", LC_ALL="C.UTF-8", LANG="C", LC_CTYPE="C")
        self.assertNotIn("setlocale", r.stderr)
        self.assertEqual((self.estado / "localidade").read_text(), "sem C.UTF-8 C sem\n")


class RefComRefs(Ambiente, unittest.TestCase):
    """FECHAR-REF-COM-REFS: `refs/...` no lugar do nome da branch é recusado com o nome certo a usar, no ensaio e na rodada real."""

    def test_ref_completa_e_recusada_no_ensaio_e_na_rodada_real(self):
        for ref in ("refs/remotes/origin/melhoria/x", "refs/heads/melhoria/x"):
            for rodar in (self.ensaio, self.fechar):
                with self.subTest(ref=ref, rodar=rodar.__name__):
                    r = rodar("p1", "--ref", ref)
                    self.assert_parou(r, "--ref pede só o nome da branch")
                    self.assertNotIn("origin/refs/", r.stderr)
                    self.assertEqual(self.chamadas(), [])

    def test_item_de_lote_com_ref_completa_e_recusado(self):
        for rodar in (self.ensaio, self.fechar):
            with self.subTest(rodar=rodar.__name__):
                r = rodar("--lote", "p1:melhoria/x", "p2:refs/heads/melhoria/y")
                self.assert_parou(r, "--lote: o item p2:refs/heads/melhoria/y pede só o nome da branch")
                self.assertEqual(self.chamadas(), [])


class IndexLock(Ambiente, unittest.TestCase):
    """FECHAR-DRYRUN-SEM-INDEX-LOCK: o `index.lock` na worktree da branch para o ensaio com a frase da rodada real."""

    def setUp(self):
        super().setUp()
        self.arvore = self.tmp / "wt-x"
        self.git("worktree", "add", "-q", str(self.arvore), "melhoria/x")
        self.lock = Path(self.git("-C", str(self.arvore), "rev-parse", "--absolute-git-dir")) / "index.lock"

    def test_lock_na_worktree_da_branch_para_o_ensaio_como_a_rodada_real(self):
        self.lock.write_text("")
        ensaio, real = self.ensaio("p1", "--ref", "melhoria/x"), self.fechar("p1", "--ref", "melhoria/x")
        for r in (ensaio, real):
            self.assert_parou(r, "parou antes do passo 1: há um lock do git na worktree de melhoria/x", f"rm {self.lock}")
            self.assertNotIn("[1]", r.stdout)
        self.assertTrue(self.lock.exists())  # só avisa: nunca apaga

    def test_worktree_sem_lock_ou_com_a_pasta_apagada_segue_no_ensaio(self):
        for caso in ("sem lock", "pasta apagada"):
            with self.subTest(caso=caso):
                if caso == "pasta apagada":
                    base.shutil.rmtree(self.arvore)
                r = self.ensaio("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_worktree_com_a_pasta_git_ilegivel_para_o_ensaio(self):
        (self.arvore / ".git").write_text("gitdir: /nao/existe\n")
        for rodar in (self.ensaio, self.fechar):
            with self.subTest(rodar=rodar.__name__):
                self.assert_parou(rodar("p1", "--ref", "melhoria/x"), "não consegui ler a pasta git da worktree")


class PromoverP1(Ambiente, unittest.TestCase):
    """PROMOVER-DRYRUN-SEM-P1: o ensaio da promoção confere a versão da marca, como o P1 da rodada real."""

    def marca(self, versao):
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge"' + versao + "\n}\n")
        self.git("commit", "-q", "--allow-empty", "-am", "chore(release): marca")
        self.git("push", "-q", "origin", "develop")
        return self.git("rev-parse", "HEAD")

    def test_versao_que_o_p1_recusa_para_o_ensaio_com_a_frase_da_rodada_real(self):
        for versao, trecho in ((',\n  "version": "0.9.0-rc1"', "a versão 0.9.0-rc1 não é X.Y.Z"), ("", "não li a versão X.Y.Z")):
            with self.subTest(versao=versao):
                sha = self.marca(versao)
                ensaio, real = self.ensaio("r", "--promover", sha), self.fechar("r", "--promover", sha, "--espera", "0")
                for r in (ensaio, real):
                    self.assert_parou(r, "parou no passo P1", trecho)
                    self.assertNotIn("[P3]", r.stdout)
                    self.assertEqual(self.chamadas(), [])
                self.assertEqual(ensaio.stderr, real.stderr)

    def test_versao_boa_segue_no_ensaio(self):
        r = self.ensaio("r", "--promover", self.marca(',\n  "version": "0.9.0"'))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[P6]", r.stdout)


if __name__ == "__main__":
    unittest.main()
