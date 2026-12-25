"""bin/forge-copia limpar (WORKTREE-REMOVE-LIMPAR-E-FECHAR, corte 1, v049 E1.2949; furo E1.2842): a worktree do item acabado sai
como no varrer --apagar (PR 1591), por troca de nome para o .lixo/ e rmtree pelo fd, só se a pasta movida é a conferida, e a
administração <comum>/worktrees/<id> dela depois, pelo fd; nunca `git worktree remove` nem `prune`, que apagam pelo caminho e
seguem o link trocado no meio. O fim do item é falso (sem gh nem rede, R-CUSTO)."""
import io
import os
import subprocess
import sys
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_copia import BIN, Base  # noqa: E402

QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


class LimparWorktree(Base):
    def setUp(self):
        super().setUp()
        falsos = self.home.parent / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text("#!/bin/sh\nexit 1\n")  # nenhum gh de verdade (R-CUSTO)
        (falsos / "gh").chmod(0o755)
        self.env["PATH"] = f"{falsos}:{os.environ['PATH']}"
        (self.origem / "sub").mkdir()
        (self.origem / "sub" / "f").write_text("x\n")
        self.git(self.origem, "add", "sub")
        self.git(self.origem, *QUEM, "commit", "-q", "-m", "sub")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.wt = self.pasta / "wt"
        self.w = self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(self.w), "--branch", "melhoria/w").returncode, 0)
        self.admin = self.origem / ".git" / "worktrees" / "w1"
        self.sentinela = self.fora / "sentinela"
        self.sentinela.mkdir()
        (self.sentinela / "segredo").write_text("fica\n")

    def limpar(self, antes=None, trocas=()):
        """Roda `forge-copia limpar wt/w1` no processo, com o item acabado; para cada nome de `antes`, a ação roda com os mesmos
        argumentos logo antes da função (a que falta no módulo não é trocada); `trocas` são (objeto, nome, side_effect).
        Devolve (rc, saída e erro, argvs de todo subprocess.run)."""
        mod = SourceFileLoader("forge_copia_limpar_worktree", str(BIN)).load_module()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        saida, argvs, run = io.StringIO(), [], subprocess.run
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stdout(saida), redirect_stderr(saida), ExitStack() as p:
            p.enter_context(mock.patch.object(mod, "fim_do_item", return_value=None))
            p.enter_context(mock.patch.object(mod.subprocess, "run", side_effect=lambda c, *a, **k: (argvs.append(list(c)),
                                                                                                     run(c, *a, **k))[1]))
            for n, acao in (antes or {}).items():
                if hasattr(mod, n):
                    original = getattr(mod, n)
                    p.enter_context(mock.patch.object(mod, n, side_effect=lambda *a, _o=original, _f=acao: (_f(*a), _o(*a))[1]))
            for alvo, n, efeito in trocas:
                p.enter_context(mock.patch.object(alvo, n, side_effect=efeito))
            rc = mod.main(["limpar", str(self.w)])
        return rc, saida.getvalue(), argvs

    def intacta(self):
        self.assertEqual((self.sentinela / "segredo").read_text(), "fica\n")
        self.assertEqual(sorted(p.name for p in self.sentinela.iterdir()), ["segredo"])

    def test_sai_pelo_fd_sem_git_worktree_remove_nem_prune(self):
        rc, saida, argvs = self.limpar()
        self.assertEqual(rc, 0, saida)
        self.assertGreater(len(argvs), 3)
        self.assertEqual([a for a in argvs if "worktree" in a and ({"remove", "prune"} & set(a))], [])
        self.assertFalse(self.w.exists())
        self.assertFalse(self.admin.exists())
        self.assertNotIn(str(self.w), self.git(self.origem, "worktree", "list").stdout)
        self.assertEqual(self.git(self.origem, "branch", "--list", "melhoria/w").stdout.strip(), "melhoria/w")
        self.assertEqual(os.listdir(self.wt / ".lixo"), [])

    def troca_por_link(self, *_):
        """A worktree conferida vira link para a sentinela entre a conferência e a remoção."""
        os.rename(self.w, self.fora / "w1-movida")
        os.symlink(self.sentinela, self.w)

    def test_copia_trocada_por_link_entre_a_conferencia_e_a_remocao_volta_ao_nome(self):
        rc, saida, _ = self.limpar(antes={"abrir_pasta": self.troca_por_link})
        self.assertEqual(rc, 1, saida)
        self.assertIn("mudou (link ou outra pasta) entre a conferência e a remoção; voltou ao nome", saida)
        self.assertTrue(self.w.is_symlink())
        self.intacta()
        self.assertTrue(self.admin.is_dir())

    def test_copia_trocada_que_nao_volta_ao_nome_fica_no_lixo_como_fica(self):
        original = os.rename

        def rename(src, dst, **kw):
            if dst == "w1" and str(src).startswith("w1-"):
                raise OSError(17, "o nome foi tomado")
            return original(src, dst, **kw)
        rc, saida, _ = self.limpar(antes={"abrir_pasta": self.troca_por_link}, trocas=[(os, "rename", rename)])
        self.assertEqual(rc, 1, saida)
        self.assertIn("mudou entre a conferência e a remoção; está em .lixo/'fica-w1-", saida)
        self.assertEqual(len(list((self.wt / ".lixo").glob("fica-w1-*"))), 1)
        self.intacta()

    def test_link_trocado_durante_o_rmtree_nao_apaga_o_alvo(self):
        """No rmtree da worktree no .lixo, entre o lstat e o open de `sub/`, ela vira link para a sentinela: o rmtree pelo fd para."""
        original, feito = os.open, []

        def abrir(caminho, flags, mode=0o777, *, dir_fd=None):
            if dir_fd is not None and caminho == "sub" and not feito:
                sub = next((self.wt / ".lixo").glob("w1-*")) / "sub"
                feito.append(sub)
                os.rename(sub, sub.with_name("sub-movida"))
                os.symlink(self.sentinela, sub)
            return original(caminho, flags, mode, dir_fd=dir_fd)
        rc, saida, _ = self.limpar(trocas=[(os, "open", abrir)])
        self.assertTrue(feito, saida)  # a remoção passou pelo rmtree do processo, não por um git que apaga pelo caminho
        self.assertEqual(rc, 1, saida)
        self.assertIn("não consegui apagar", saida)
        self.intacta()

    def test_administracao_que_nao_aponta_para_ela_fica(self):
        (self.admin / "gitdir").write_text(f"{self.fora / 'outra' / '.git'}\n")
        rc, saida, _ = self.limpar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("a administração da worktree em <comum>/worktrees não aponta para ela", saida)
        self.assertTrue((self.w / "sub" / "f").is_file())

    def test_travada_fica(self):
        self.git(self.origem, "worktree", "lock", str(self.w))
        rc, saida, _ = self.limpar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("worktree travada (git worktree lock)", saida)
        self.assertTrue((self.w / "sub" / "f").is_file())

    def test_lixo_que_e_link_fica_e_o_alvo_tambem(self):
        self.wt.joinpath(".lixo").symlink_to(self.sentinela)
        rc, saida, _ = self.limpar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não abri a pasta dela nem o .lixo sem seguir link", saida)
        self.assertTrue((self.w / "sub" / "f").is_file())
        self.intacta()

    def com_git(self, no_git):
        """O limpar com `no_git(argv, resultado)` no lugar do resultado de cada subprocess.run."""
        run = subprocess.run
        with mock.patch.object(subprocess, "run", side_effect=lambda c, *a, **k: no_git(list(c), run(c, *a, **k))):
            return self.limpar()

    def test_ls_files_que_falha_fica(self):
        """COPIA-MARCA-NO-INDICE (v052 E900.107): sem ler as marcas do índice, a cópia fica. Falha simulada, com a saída vazia: não se
        achou estado real em que o ls-files falhe e o status passe."""
        def falha(cmd, r):
            return subprocess.CompletedProcess(cmd, 128, "", "") if {"ls-files", "-v"} <= set(cmd) else r
        rc, saida, argvs = self.com_git(falha)
        self.assertEqual(rc, 2, saida)
        self.assertEqual(len([a for a in argvs if {"ls-files", "-v"} <= set(a)]), 1)
        self.assertIn("tem índice que não abre (git ls-files falhou); ela fica", saida)
        self.assertTrue((self.w / "sub" / "f").is_file())

    def test_marca_posta_depois_do_ultimo_status_fica(self):
        """A leitura das marcas vem depois do status: o bit e a edição logo depois do último status ainda seguram a cópia."""
        vistos = []

        def marca(cmd, r):
            if "status" in cmd:
                vistos.append(cmd)
                if len(vistos) == 2:  # o 1.º é o do avaliar; o 2.º, o do apagar
                    self.git(self.w, "update-index", "--skip-worktree", "sub/f")
                    (self.w / "sub" / "f").write_text("só aqui\n")
            return r
        rc, saida, _ = self.com_git(marca)
        self.assertEqual(len(vistos), 2)
        self.assertEqual(rc, 2, saida)
        self.assertIn("marca no índice que esconde mudança do `git status`: 'sub/f'", saida)
        self.assertEqual((self.w / "sub" / "f").read_text(), "só aqui\n")

    def test_copia_que_some_antes_de_apagar_e_recusada(self):
        rc, saida, _ = self.limpar(antes={"apagar": lambda *_: os.rename(self.w, self.fora / "w1-movida")})
        self.assertEqual(rc, 2, saida)
        self.assertIn("sumiu durante a consulta ao gh", saida)


if __name__ == "__main__":
    unittest.main()
