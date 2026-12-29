"""bin/forge-copia limpar: o clone sai como a worktree (LIMPAR-CORRIDA-ANTES-DO-RM e I2312-0735, v052 E900.719).

O que é escrito entre a última conferência e a remoção não se perde: o clone vai por troca de nome para o .lixo/, é conferido de novo ali
e, se algo mudou, volta ao nome. O clone de outro repositório (origin diferente do da pasta de onde o limpar roda) fica, como no varrer.
Só cópias fictícias, em pasta temporária; o gh e o origin são falsos."""
import io
import os
import sys
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_interrompida as interrompida  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer as varrer  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


class LimparCorrida(interrompida.Parada, varrer.BaseVarrer):
    def limpar(self, d, na_janela):
        """O limpar no processo, com `na_janela()` logo depois da última conferência feita no nome da cópia (a do apagar). Devolve
        (rc, saída e erro)."""
        mod = SourceFileLoader("forge_copia_limpar_corrida", str(varrer.BIN)).load_module()
        original, vistas = mod.sujeira, []

        def sujeira(g, real, *a, **k):
            motivo = original(g, real, *a, **k)
            vistas.append(real)
            if len(vistas) == 2:  # a 1.ª é a do avaliar; a 2.ª, a do apagar
                na_janela()
            return motivo
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        saida = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), redirect_stdout(saida), redirect_stderr(saida), \
                mock.patch.object(mod, "sujeira", side_effect=sujeira):
            rc = mod.main(["limpar", str(d)])
        self.assertEqual(vistas[:2], [str(d)] * 2, saida.getvalue())
        return rc, saida.getvalue()

    def assertFicou(self, d, resultado, motivo):
        rc, saida = resultado
        self.assertEqual(rc, 1, saida)
        self.assertIn(motivo, saida)
        self.assertIn(f"mudou no rename e voltou ao nome {d.name!r}", saida)
        self.assertTrue((d / ".git").is_dir())
        self.assertEqual(self.lixo(), [])

    def test_arquivo_escrito_na_janela_nao_se_perde(self):
        d = self.novo("c1")
        resultado = self.limpar(d, lambda: (d / "escrito").write_text("só aqui"))
        self.assertTrue((d / "escrito").is_file(), resultado[1])
        self.assertEqual((d / "escrito").read_text(), "só aqui")
        self.assertFicou(d, resultado, "tem mudança ou arquivo novo")

    def test_commit_feito_na_janela_nao_se_perde(self):
        d = self.novo("c1")
        resultado = self.limpar(d, lambda: self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "na-janela"))
        self.assertFicou(d, resultado, "tem commit fora da origem")
        self.assertEqual(self.git(d, "log", "-1", "--format=%s").stdout, "na-janela\n")

    def test_branch_config_ou_origin_trocados_na_janela_seguram(self):
        for nome, acao, motivo in (("c1", ("switch", "-q", "-c", "outra"), "a branch dela mudou"),
                                   ("c2", ("config", "core.editor", "x"), "fora da lista permitida: 'core.editor'"),
                                   ("c3", ("remote", "set-url", "origin", str(self.fora)), "o origin dela não é o desta pasta")):
            with self.subTest(acao=acao):
                d = self.novo(nome)
                self.assertFicou(d, self.limpar(d, lambda d=d, acao=acao: self.git(d, *acao)), motivo)

    def test_clone_limpo_sai_e_nada_sobra(self):
        d = self.novo("c1")
        rc, saida = self.limpar(d, lambda: None)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"apaguei a cópia {d} da branch melhoria/x", saida)
        self.assertEqual((d.exists(), self.lixo()), (False, []))

    def test_clone_destacado_do_fechamento_sai_e_o_que_entra_numa_branch_na_janela_fica(self):
        for nome, acao, rc in (("d1", ("status",), 0), ("d2", ("switch", "-q", "-c", "outra"), 1)):
            with self.subTest(acao=acao):
                d = self.wt / nome
                self.assertEqual(self.copia("clone", str(d), "--d2", "--origem", str(self.origem)).returncode, 0)
                resultado = self.limpar(d, lambda d=d, acao=acao: self.git(d, *acao))
                if rc:
                    self.assertFicou(d, resultado, "a branch dela mudou")
                else:
                    self.assertEqual((resultado[0], d.exists(), self.lixo()), (0, False, []), resultado[1])

    def test_interrompido_na_janela_com_escrita_volta_ao_nome_na_rodada_seguinte(self):
        d = self.novo("c1")
        self.parar("janela", d, "escreve", ("limpar", str(d)))
        self.no_lixo(d)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertVoltou(d, r.stdout)

    def test_interrompido_no_meio_da_remocao_a_rodada_seguinte_termina(self):
        d = self.novo("c1")
        self.parar("rmtree", d, args=("limpar", str(d)))
        sobra = self.no_lixo(d)
        self.assertTrue(sobra.endswith("-ok"), sobra)
        r = self.copia("varrer", "--apagar")
        self.assertIn(f"terminei .lixo/{sobra!r}", r.stdout)
        self.assertEqual((d.exists(), self.lixo()), (False, []))

    def test_limpar_de_dentro_da_worktree_nao_regrava_a_administracao(self):
        """O git que lê o origin da pasta corrente roda também com ela já no .lixo: o gitdir da administração segue no nome."""
        d = self.wt / "w1"
        self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/w1").returncode, 0)
        gitdir = self.origem / ".git" / "worktrees" / "w1" / "gitdir"
        os.utime(gitdir, (time.time() - 2 * 86400,) * 2)
        self.assertIn("voltou ao nome 'w1'", self.parar("", d, "escreve", ("limpar", str(d)), rc=1, cwd=d))
        self.assertEqual(((d / "escrito").read_text(), gitdir.read_text()), ("só aqui", f"{d}/.git\n"))

    def test_clone_de_outro_repositorio_fica(self):
        d = self.novo("c1")
        self.git(d, "remote", "set-url", "origin", str(self.fora / "outro.git"))
        for mais in ((), ("--seco",)):
            with self.subTest(mais=mais):
                r = self.copia("limpar", str(d), *mais)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("o origin dela não é o desta pasta", r.stderr)
                self.assertTrue((d / ".git").is_dir())


if __name__ == "__main__":
    unittest.main()
