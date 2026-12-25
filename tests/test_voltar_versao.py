"""v052 E900.290: a conferência do `forge voltar-versao` lê o projeto como o `forge-upgrade`, sem rodar o filtro que ele define.

A montagem é a de `test_atualizar_grava_git_neutro` (repositório descartável); o filtro só cria um arquivo-marca."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # também no modo `tests.<módulo>`
import test_atualizar_grava_git_neutro as grava  # noqa: E402


class FiltroDoProjeto(grava.Aninhado):
    upgrade_com_migracao, sub_em_outro_commit = grava.Gravar.upgrade_com_migracao, grava.Gravar.sub_em_outro_commit
    RAMO = grava.Voltar.RAMO
    voltar, recusa = grava.Voltar.voltar, grava.Voltar.recusa
    upgrade_com_o_sub_pendente, so_o_sub_pendente = grava.Voltar.upgrade_com_o_sub_pendente, grava.Voltar.so_o_sub_pendente

    def setUp(self):
        """O upgrade feito num projeto que guarda o `a.dat` pelo filtro da própria config, e o índice com data velha (o git relê tudo)."""
        super().setUp()
        for chave in ("clean", "smudge"):
            self.git("config", f"filter.m.{chave}", str(self.isca))
        for ramo in ("develop", "trabalho"):  # o mesmo conteúdo nas duas: a troca de branch não precisa regravar o arquivo
            self.git("switch", "-q", ramo)
            (self.proj / ".gitattributes").write_text("*.dat filter=m\n", encoding="utf-8")
            (self.proj / "a.dat").write_text("texto\n", encoding="utf-8")
            self.git("add", ".gitattributes", "a.dat")
            self.git("commit", "-q", "-m", "com filtro")
        self.upgrade_com_o_sub_pendente()
        os.utime(self.proj / ".git" / "index", (1, 1))
        self.marca.unlink(missing_ok=True)

    def test_projeto_limpo_volta_sem_a_conferencia_rodar_o_filtro(self):
        """A marca é vista na troca do plugin, que vem logo depois da conferência (a troca de branch, depois, grava como o git grava)."""
        rodou, carregar = [], grava.carregar

        def com_espiao(nome):
            modulo = carregar(nome)
            real = modulo.voltar_projeto
            modulo.voltar_projeto = lambda *args: rodou.append(self.marca.exists()) or real(*args)
            return modulo
        with mock.patch.object(grava, "carregar", com_espiao):
            codigo, dito, trocou = self.voltar()
        self.assertEqual((codigo, trocou), (0, True), dito)
        self.assertEqual(rodou, [False], "a conferência rodou o filtro do projeto")
        self.assertEqual(self.git("branch", "--show-current"), "trabalho")

    def test_mudanca_real_arquivo_novo_e_so_a_data_seguem_recusados_sem_o_filtro(self):
        arquivo, solto = self.proj / "a.dat", self.proj / "solto.txt"
        casos = {"mesmo tamanho": lambda: arquivo.write_text("outro\n", encoding="utf-8"),
                 "arquivo novo": lambda: solto.write_text("x", encoding="utf-8"),
                 "só a data, como no forge-upgrade": lambda: os.utime(arquivo, (1, 1))}
        for caso, fazer in casos.items():
            with self.subTest(caso):
                fazer()
                self.recusa("Há mudanças não salvas")
                self.nao_rodou()
                solto.unlink(missing_ok=True)

    def test_arquivo_novo_segue_recusado_com_a_config_que_o_esconde(self):
        """`status.showUntrackedFiles=no` no projeto ou no submódulo não tira o arquivo novo da conferência, como no `forge-upgrade`."""
        for caso, pasta in (("no projeto", self.proj), ("no submódulo em outro commit", self.sub)):
            with self.subTest(caso):
                self.git("config", "status.showUntrackedFiles", "no", em=pasta)
                (pasta / "solto.txt").write_text("x", encoding="utf-8")
                self.recusa("Há mudanças não salvas")
                (pasta / "solto.txt").unlink()


if __name__ == "__main__":
    unittest.main()
