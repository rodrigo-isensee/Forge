"""bin/forge-copia varrer --apagar (WORKTREE-REMOVE-SEGUE-LINK, v049 E1.2830, A13 da seção 7 de
docs/security/ameacas/v049-copia-apaga-ao-enviar.md): a worktree sai como o clone, por troca de nome e rmtree pelo fd, e a
administração <comum>/worktrees/<id> dela depois, pelo fd; nunca `git worktree remove` nem `prune`, que apagam pelo caminho e
seguem a subpasta trocada por link no meio da remoção. O gh é o falso de test_forge_copia (sem rede, R-CUSTO)."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer as varrer  # noqa: E402


class WorktreeSemSeguirLink(varrer.BaseVarrer):
    no_processo = varrer.Apagar.no_processo

    def worktree(self, nome, branch):
        """Worktree limpa e velha com a subpasta rastreada `sub/` (na base, para não ser commit fora da origem)."""
        if not (self.origem / "sub").exists():
            (self.origem / "sub").mkdir()
            (self.origem / "sub" / "f").write_text("x\n")
            self.git(self.origem, "add", "sub")
            self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "sub")
            self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        w = self.wt / nome
        self.assertEqual(self.copia("worktree", str(w), "--branch", branch).returncode, 0)
        return self.envelhecer(w)

    def admin(self, nome):
        return self.origem / ".git" / "worktrees" / nome

    def test_t15a_nenhum_git_worktree_remove_nem_prune(self):
        self.worktree("w1", "melhoria/w")
        argvs = []
        rc, saida, _ = self.no_processo(antes={"ler": lambda cmd, *_: argvs.append(list(cmd))})
        self.assertEqual(rc, 0, saida)
        self.assertIn("apagada 'w1': ", saida)
        self.assertGreater(len(argvs), 3)
        self.assertEqual([a for a in argvs if "worktree" in a and ({"remove", "prune"} & set(a))], [])
        self.assertFalse((self.wt / "w1").exists())
        self.assertFalse(self.admin("w1").exists())
        self.assertNotIn(str(self.wt / "w1"), self.git(self.origem, "worktree", "list").stdout)

    def test_t15b_link_trocado_durante_o_rmtree_nao_apaga_o_alvo(self):
        """No rmtree da worktree no .lixo, entre o lstat e o open de `sub/`, um agente a troca por link para uma sentinela fora
        da pasta das cópias: o rmtree pelo fd vê a troca e para; a sentinela fica intacta."""
        self.worktree("w1", "melhoria/w")
        sentinela = self.fora / "sentinela"
        sentinela.mkdir()
        (sentinela / "segredo").write_text("fica\n")
        original, feito = os.open, []

        def abrir(caminho, flags, mode=0o777, *, dir_fd=None):
            if dir_fd is not None and caminho == "sub" and not feito:
                sub = next((self.wt / ".lixo").glob("w1-*")) / "sub"
                feito.append(sub)
                os.rename(sub, sub.with_name("sub-movida"))
                os.symlink(sentinela, sub)
            return original(caminho, flags, mode, dir_fd=dir_fd)
        with mock.patch.object(os, "open", side_effect=abrir):
            rc, saida, _ = self.no_processo()
        self.assertTrue(feito, saida)  # a remoção passou pelo rmtree do processo, não por um git que apaga pelo caminho
        self.assertEqual(rc, 1, saida)
        self.assertIn("fica 'w1': não consegui apagar", saida)
        self.assertEqual((sentinela / "segredo").read_text(), "fica\n")
        self.assertEqual(sorted(p.name for p in sentinela.iterdir()), ["segredo"])

    def test_t15c_administracao_sai_so_quando_aponta_para_a_copia(self):
        """w1 sai com a administração dela; w2, suja, fica com a dela; w3, com o gitdir da administração apontado para outro
        lugar, fica inteira (a administração não é a dela)."""
        for n in ("w1", "w2", "w3"):
            self.worktree(n, f"melhoria/{n}")
        (self.wt / "w2" / "nao-enviado").write_text("x\n")
        (self.admin("w3") / "gitdir").write_text(f"{self.fora / 'outra' / '.git'}\n")
        rc, saida, _ = self.no_processo()
        self.assertEqual(rc, 0, saida)
        self.assertIn("apagada 'w1': ", saida)
        self.assertFalse(self.admin("w1").exists())
        self.assertIn("fica 'w2': ", saida)
        self.assertTrue(self.admin("w2").is_dir())
        self.assertIn("fica 'w3': a administração da worktree", saida)
        self.assertTrue(self.admin("w3").is_dir())
        self.assertTrue((self.wt / "w3" / "sub" / "f").is_file())

    def na_administracao(self, troca):
        """Roda o --apagar com `troca()` logo antes da leitura da administração (depois da conferência pela sombra)."""
        self.worktree("w1", "melhoria/w")
        rc, saida, _ = self.no_processo(antes={"administracao": lambda *_: troca()})
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'w1': a administração da worktree", saida)
        self.assertTrue((self.wt / "w1" / "sub" / "f").is_file())
        return saida

    def test_administracao_trocada_por_link_nao_e_seguida(self):
        """A pasta <comum>/worktrees/<id> trocada por link para uma cópia dela: não abre sem seguir link, e a worktree fica,
        com o alvo do link intacto."""
        copia = self.fora / "admin-w1"

        def troca():
            os.rename(self.admin("w1"), copia)
            os.symlink(copia, self.admin("w1"))
        self.na_administracao(troca)
        self.assertTrue((copia / "gitdir").is_file())

    def test_gitdir_da_administracao_trocado_por_link_fica(self):
        """O arquivo gitdir de <comum>/worktrees/<id> trocado por link para um arquivo de fora com o mesmo texto: a leitura não
        segue link."""
        def troca():
            texto = (self.admin("w1") / "gitdir").read_text()
            (self.fora / "gitdir-w1").write_text(texto)
            (self.admin("w1") / "gitdir").unlink()
            os.symlink(self.fora / "gitdir-w1", self.admin("w1") / "gitdir")
        self.na_administracao(troca)

    def test_worktrees_trocada_por_link_na_remocao_nao_apaga_o_alvo(self):
        """<comum>/worktrees trocada por link para uma cópia dela logo antes de a administração sair: a pasta não abre sem seguir
        link, e a administração na cópia de fora fica."""
        self.worktree("w1", "melhoria/w")
        wts, copia = self.origem / ".git" / "worktrees", self.fora / "worktrees"

        def troca(*_):
            os.rename(wts, copia)
            os.symlink(copia, wts)
        rc, saida, _ = self.no_processo(antes={"tirar_administracao": troca})
        self.assertEqual(rc, 1, saida)
        self.assertIn("fica 'w1': não consegui apagar", saida)
        self.assertTrue((copia / "w1" / "gitdir").is_file())

    def test_git_da_worktree_fora_de_worktrees_fica(self):
        """O .git da worktree apontado para uma pasta fora de <comum>/worktrees com o mesmo nome e um gitdir que aponta para ela."""
        falsa = self.fora / "x" / "w1"

        def troca():
            falsa.mkdir(parents=True)
            (falsa / "gitdir").write_text(f"{self.wt / 'w1' / '.git'}\n")
            (self.wt / "w1" / ".git").write_text(f"gitdir: {falsa}\n")
        self.na_administracao(troca)
        self.assertTrue(self.admin("w1").is_dir())

if __name__ == "__main__":
    unittest.main()
