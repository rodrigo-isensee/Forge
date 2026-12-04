"""FORGE-CHECK-GIT-EM-LOTE (v048 E14.1499): `desde_valido` e `base_sha_como_desde` (bin/forge-check) perguntam ao git pelo trabalho
da branch num `rev-list <head> --not <base>` só (`trabalho_da_branch`), não 3 a 4 processos por linha do `## Histórico`. A escolha
segue a mesma: a linha ancestral do head e fora da base; a base que não resolve não tira nada; o head que não resolve e o git que
falha dão o conjunto vazio (falha fechada)."""
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

AQUI = Path(__file__).resolve().parent
fc = SourceFileLoader("forge_check_git_em_lote", str(AQUI.parent / "bin" / "forge-check")).load_module()

FALTA = "f" * 40  # sha40 que não existe no repositório


class GitEmLote(unittest.TestCase):
    """base: b0 <- b1 (Base-sha) <- c1 <- c2 <- c3 (head); o `origin/develop` fica em b1."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.b0, self.b1 = self.commit("b0"), self.commit("b1")
        self.c1, self.c2, self.c3 = self.commit("c1"), self.commit("c2"), self.commit("c3")

    def git(self, *args):
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        r = subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@t",
                            "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commit(self, msg):
        self.git("commit", "-q", "--allow-empty", "-m", msg)
        return self.git("rev-parse", "HEAD")

    @staticmethod
    def historico(*shas):
        return "## Histórico\n" + "".join(f"- 2026-12-03 10:0{n}: entrega conferida {s}\n" for n, s in enumerate(shas))

    def contar(self, falhar=None):
        """Grava os subcomandos do git; `falhar` (o subcomando) devolve 128 com uma saída parcial, sem rodar o git."""
        feitas, original = [], fc.git

        def git(raiz, *args, **kw):
            feitas.append(args)
            return (128, self.c2) if falhar and args[0] == falhar else original(raiz, *args, **kw)
        troca = mock.patch.object(fc, "git", git)
        troca.start()
        self.addCleanup(troca.stop)
        return feitas

    def test_a_ultima_linha_da_branch_vale_e_a_da_base_nao(self):
        texto = self.historico(self.c1, self.c2, self.b0, FALTA)
        self.assertEqual(fc.desde_valido(self.dir, texto, self.c3, self.b1), (self.c2, "conferida"))

    def test_processos_do_git_nao_crescem_com_as_linhas(self):
        feitas = self.contar()
        texto = self.historico(*([self.b0] * 40), self.c1, *([FALTA] * 40))
        self.assertEqual(fc.desde_valido(self.dir, texto, self.c3, self.b1), (self.c1, "conferida"))
        self.assertLessEqual(len(feitas), 4, feitas)
        feitas.clear()
        self.assertFalse(fc.base_sha_como_desde(self.dir, texto, self.b1, self.c3))
        self.assertLessEqual(len(feitas), 5, feitas)

    def test_sem_linha_nao_roda_o_git_no_desde_valido(self):
        feitas = self.contar()
        self.assertEqual(fc.desde_valido(self.dir, "## Histórico\n", self.c3, self.b1), (None, None))
        self.assertEqual(feitas, [])

    def test_base_ref_que_nao_resolve_nao_tira_nada(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1, "refs/remotes/origin/nao-existe"), {self.c1, self.c2, self.c3})

    def test_base_ref_tira_o_que_ja_entrou(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1, self.c1), {self.c2, self.c3})

    def test_head_que_nao_resolve_da_vazio(self):
        self.assertEqual(fc.trabalho_da_branch(self.dir, FALTA, self.b1), set())

    def test_rev_list_que_falha_da_vazio(self):
        self.contar(falhar="rev-list")
        self.assertEqual(fc.trabalho_da_branch(self.dir, self.c3, self.b1), set())
        self.assertEqual(fc.desde_valido(self.dir, self.historico(self.c2), self.c3, self.b1), (None, None))

    def test_conferida_da_branch_impede_o_base_sha_como_desde(self):
        self.assertFalse(fc.base_sha_como_desde(self.dir, self.historico(self.c1), self.b1, self.c3))
        self.assertTrue(fc.base_sha_como_desde(self.dir, self.historico(self.b0), self.b1, self.c3))  # a da base não conta


if __name__ == "__main__":
    unittest.main()
