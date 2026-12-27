"""v052 E900.437: a volta de versão não copia por cima do arquivo marcado no índice (`skip-worktree` ou `assume-unchanged`)
que tem mudança local, porque o `git status` não a mostra. Repositório de brinquedo no TMPDIR, o mesmo da volta esparsa."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_voltar_versao_esparso as base  # noqa: E402

COBRE = ("bin/forge-voltar-versao",)
MARCAS = ("--skip-worktree", "--assume-unchanged")
MUDA = ".forge/fora/muda"
SEM_MUDA = ["A\t.forge/fora/velho", "M\t.forge/versao"]
AVISO = "Não copiei por cima"


class VoltaComEscondido(unittest.TestCase):
    # só os ajudantes: herdar a classe rodaria de novo os testes da volta esparsa
    ESPERADO = base.VoltaEsparsa.ESPERADO
    setUp = base.VoltaEsparsa.setUp
    atualizar = base.VoltaEsparsa.atualizar
    escrever = base.VoltaEsparsa.escrever
    git = base.VoltaEsparsa.git
    esparso = base.VoltaEsparsa.esparso
    voltar = base.VoltaEsparsa.voltar
    registrados = base.VoltaEsparsa.registrados

    def marcar(self, marca, nome, texto=None):
        self.git("update-index", marca, nome)
        if texto is not None:
            (self.proj / nome).write_bytes(texto)

    def recomecar(self):
        self.doCleanups()
        self.setUp()

    def test_marcado_com_mudanca_fica_byte_a_byte_e_e_listado(self):
        for marca in MARCAS:
            with self.subTest(marca=marca):
                self.recomecar()
                self.marcar(marca, MUDA, b"PESSOAL\r\n\x00")
                codigo, dito, adds = self.voltar()
                self.assertEqual(codigo, 0, dito)
                self.assertEqual((self.proj / MUDA).read_bytes(), b"PESSOAL\r\n\x00")
                self.assertIn(AVISO, dito)
                self.assertIn(f"  - {MUDA}", dito)
                self.assertIn("peça ajuda ao Jarvis", dito)
                self.assertNotIn(f":(literal){MUDA}", adds[0])
                self.assertEqual((self.proj / ".forge" / "versao").read_text(encoding="utf-8"), "0.0.0\n")
                self.assertEqual(self.registrados(), SEM_MUDA)

    def test_marcado_sem_mudanca_volta(self):
        for marca in MARCAS:
            with self.subTest(marca=marca):
                self.recomecar()
                self.marcar(marca, MUDA)
                codigo, dito, adds = self.voltar()
                self.assertEqual(codigo, 0, dito)
                self.assertEqual((self.proj / MUDA).read_text(encoding="utf-8"), "a\n")
                self.assertNotIn(AVISO, dito)
                if marca == "--skip-worktree":  # continua fora do `git add`, como antes
                    self.assertNotIn(f":(literal){MUDA}", adds[0])
                    self.assertIn(f"  - {MUDA}", dito)

    def test_marcado_fora_do_cone_volta(self):
        self.esparso()
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual((self.proj / MUDA).read_text(encoding="utf-8"), "a\n")
        self.assertNotIn(AVISO, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)

    def test_fim_de_linha_que_o_git_iguala_nao_conta_como_mudanca(self):
        self.git("config", "core.autocrlf", "true")
        self.marcar("--assume-unchanged", MUDA, b"b\r\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertNotIn(AVISO, dito)
        self.assertEqual((self.proj / MUDA).read_bytes(), b"a\n")

    def test_bytes_iguais_aos_do_indice_nao_contam_como_mudanca(self):
        """Gravado com `\\r\\n` e o `core.autocrlf` ligado depois: o lido pelos filtros seria outro."""
        (self.proj / MUDA).write_bytes(b"b\r\n")
        self.git("commit", "-q", "-am", "com crlf")
        self.git("config", "core.autocrlf", "true")
        self.marcar("--assume-unchanged", MUDA)
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertNotIn(AVISO, dito)

    def test_atalho_no_lugar_do_marcado_nao_e_atravessado(self):
        for marca in MARCAS:
            with self.subTest(marca=marca):
                self.recomecar()
                alheio = self.tmp / "alheio"
                alheio.write_text("b\n", encoding="utf-8")  # mesmo conteúdo do índice, e ainda assim é mudança
                self.marcar(marca, MUDA)
                (self.proj / MUDA).unlink()
                os.symlink(alheio, self.proj / MUDA)
                codigo, dito, _ = self.voltar()
                self.assertEqual(codigo, 0, dito)
                self.assertEqual(alheio.read_text(encoding="utf-8"), "b\n")
                self.assertIn(f"  - {MUDA}", dito)

    def test_atalho_para_o_caminho_escrito_no_indice_tambem_e_mudanca(self):
        """O arquivo comum cujo texto é um caminho, trocado por um atalho para ele: o texto confere, o tipo não."""
        alheio = self.tmp / "alheio"
        alheio.write_text("SO MEU\n", encoding="utf-8")
        (self.proj / MUDA).write_text(str(alheio), encoding="utf-8")
        self.git("commit", "-q", "-am", "caminho")
        self.marcar("--assume-unchanged", MUDA)
        (self.proj / MUDA).unlink()
        os.symlink(alheio, self.proj / MUDA)
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(alheio.read_text(encoding="utf-8"), "SO MEU\n")
        self.assertIn(f"  - {MUDA}", dito)

    def test_atalho_marcado_e_sem_mudanca_nao_e_listado(self):
        os.symlink("local", self.proj / ".forge" / "atalho")
        self.git("add", ".forge/atalho")
        self.git("commit", "-q", "-m", "atalho")
        self.escrever(self.ponto / "forge" / "atalho", "a\n")
        self.marcar("--skip-worktree", ".forge/atalho")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertNotIn(AVISO, dito)

    def test_nome_com_controle_sai_escapado(self):
        nome = ".forge/a\x1bb"
        self.escrever(self.proj / nome, "1\n")
        self.git("add", nome)
        self.git("commit", "-q", "-m", "nome")
        self.escrever(self.ponto / "forge" / "a\x1bb", "1\n")
        self.marcar("--assume-unchanged", nome, b"PESSOAL\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertIn("  - .forge/a\\u001bb", dito)
        self.assertNotIn("\x1b", dito)

    def test_so_o_escondido_a_voltar_nao_diz_que_esta_como_antes(self):
        self.git("revert", "--no-edit", "HEAD")
        self.marcar("--skip-worktree", ".forge/versao", b"PESSOAL\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertIn("Não há o que registrar", dito)
        self.assertNotIn("já estão como eram", dito)

    def test_marcas_que_nao_se_leem_nao_copiam_nada(self):
        self.marcar("--skip-worktree", MUDA, b"PESSOAL\n")
        carregar = base.carregar

        def sem_as_marcas():
            modulo = carregar()
            real = modulo.git
            modulo.git = lambda projeto, *args: (128, "") if args[:2] == ("ls-files", "-v") else real(projeto, *args)
            return modulo

        with mock.patch.object(base, "carregar", sem_as_marcas):
            codigo, dito, adds = self.voltar()
        self.assertEqual((codigo, adds), (1, []), dito)
        self.assertIn("Não copiei nenhum arquivo", dito)
        self.assertEqual((self.proj / MUDA).read_bytes(), b"PESSOAL\n")
        self.assertEqual((self.proj / ".forge" / "versao").read_text(encoding="utf-8"), "0.0.1\n")
        self.assertEqual(self.git("branch", "--show-current"), "develop")
        self.assertEqual(self.git("branch", "--list", base.NOVA), "")


if __name__ == "__main__":
    unittest.main()
