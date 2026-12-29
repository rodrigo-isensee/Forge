"""bin/forge-copia varrer --apagar (WORKTREE-REMOVE-SEGUE-LINK, v049 E1.2830, A13 da seção 7 de
docs/security/ameacas/v049-copia-apaga-ao-enviar.md): a worktree sai como o clone, por troca de nome e rmtree pelo fd, e a
administração <comum>/worktrees/<id> dela depois, pelo fd; nunca `git worktree remove` nem `prune`, que apagam pelo caminho e
seguem a subpasta trocada por link no meio da remoção. O gh é o falso de test_forge_copia (sem rede, R-CUSTO)."""
import os
import shutil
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
        original, rmtree, apagando, feito = os.open, shutil.rmtree, [], []

        def apagar(nome, **k):  # a conferência de uso também abre `sub/`, antes: a troca espera o rmtree pelo fd
            apagando.extend([nome] if k.get("dir_fd") is not None else [])
            return rmtree(nome, **k)

        def abrir(caminho, flags, mode=0o777, *, dir_fd=None):
            if apagando and dir_fd is not None and caminho == "sub" and not feito:
                sub = next((self.wt / ".lixo").glob("w1-*")) / "sub"
                feito.append(sub)
                os.rename(sub, sub.with_name("sub-movida"))
                os.symlink(sentinela, sub)
            return original(caminho, flags, mode, dir_fd=dir_fd)
        with mock.patch.object(os, "open", side_effect=abrir), mock.patch.object(shutil, "rmtree", side_effect=apagar):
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
        self.assertIn("a worktree já saiu, mas a administração <comum>/worktrees/w1 ficou órfã até o prune do forge-fechar", saida)
        self.assertFalse((self.wt / "w1").exists())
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

    def troca_no_rmtree(self, quando, pasta, alvo):
        """Troca `pasta` por link para `alvo` na primeira chamada de shutil.rmtree em que `quando(nome)` vale, já aberta a pasta pelo
        fd e antes da remoção; devolve a lista que marca a troca."""
        original, feito = shutil.rmtree, []

        def rm(caminho, *a, **k):
            if not feito and quando(os.path.basename(str(caminho))):
                feito.append(caminho)
                os.rename(pasta, self.fora / "movida")
                os.symlink(alvo, pasta)
            return original(caminho, *a, **k)
        self.enterContext(mock.patch.object(shutil, "rmtree", side_effect=rm))
        return feito

    def test_worktrees_trocada_por_link_depois_de_aberta_nao_apaga_o_alvo(self):
        """QA A1: <comum>/worktrees trocada por link para outra pasta com um <id> igual DEPOIS de aberta pelo fd e antes do rmtree
        da administração: o rmtree pelo fd apaga a de verdade, e o <id> do alvo fica."""
        self.worktree("w1", "melhoria/w")
        alvo = self.fora / "alvo"
        (alvo / "w1").mkdir(parents=True)
        (alvo / "w1" / "segredo").write_text("fica\n")
        feito = self.troca_no_rmtree(lambda n: n == "w1", self.origem / ".git" / "worktrees", alvo)
        rc, saida, _ = self.no_processo()
        self.assertTrue(feito, saida)
        self.assertEqual(rc, 0, saida)
        self.assertEqual((alvo / "w1" / "segredo").read_text(), "fica\n")
        self.assertFalse((self.fora / "movida" / "w1").exists())

    def test_lixo_trocado_por_link_depois_de_conferido_nao_apaga_o_alvo(self):
        """QA A2: o .lixo trocado por link para outra pasta com o mesmo nome da worktree DEPOIS do mesma() e antes do rmtree dela:
        o rmtree pelo fd do .lixo apaga a de verdade, e a pasta do alvo fica."""
        self.worktree("w1", "melhoria/w")
        alvo = self.fora / "alvo"

        def quando(nome):
            if not nome.startswith("w1-"):
                return False
            (alvo / nome).mkdir(parents=True)
            (alvo / nome / "segredo").write_text("fica\n")
            return True
        feito = self.troca_no_rmtree(quando, self.wt / ".lixo", alvo)
        rc, saida, _ = self.no_processo()
        self.assertTrue(feito, saida)
        self.assertEqual(rc, 0, saida)
        self.assertEqual((alvo / feito[0] / "segredo").read_text(), "fica\n")
        self.assertFalse((self.fora / "movida" / feito[0]).exists())

    def test_escrita_na_worktree_entre_a_conferencia_e_o_rename_volta_ao_nome(self):
        """Review A1: com o git fora, a releitura no .lixo é a segunda barreira da worktree; um arquivo escrito nela logo antes da
        troca de nome a faz voltar ao nome, com o arquivo."""
        w = self.worktree("w1", "melhoria/w")
        original = os.rename

        def rename(src, dst, **kw):
            if os.path.basename(src) == "w1":
                (w / "escrito-no-meio").write_text("x\n")
            return original(src, dst, **kw)
        with mock.patch.object(os, "rename", side_effect=rename):
            rc, saida, _ = self.no_processo()
        self.assertEqual(rc, 0, saida)
        self.assertIn("fica 'w1': ", saida)
        self.assertIn("voltou ao nome 'w1'", saida)
        self.assertTrue((w / "escrito-no-meio").is_file())
        self.assertTrue(self.admin("w1").is_dir())


if __name__ == "__main__":
    unittest.main()
