"""O apoio `copiar_forge_check` leva o script e os módulos dele, e nenhum teste volta a copiar o `forge-check` à mão (v052 E900.953)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_copia_forge_check import BIN, copiar_forge_check, copias_avulsas  # noqa: E402

TESTES = Path(__file__).resolve().parent
# Cópia só do script de propósito: o teste exige a falta de um módulo ao lado dele.
EXIGEM_A_FALTA = {
    "test_forge.py:test_copia_avulsa_do_forge_check_sai_com_2_sem_o_modulo",
    "test_forge.py:test_copia_avulsa_sem_o_modulo_sai_com_2_nos_quatro",
    "test_forge_medidas.py:test_copia_avulsa_sem_o_modulo_sai_com_2_nos_tres_e_nada_grava",
    "test_governanca.py:test_copia_avulsa_do_forge_check_segue_e_so_os_dois_saem_com_2",
    "test_voltas.py:test_copia_avulsa_sem_o_modulo_sai_com_2_nos_dois",
}


class CopiarForgeCheck(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.origem, self.destino = Path(pasta.name) / "origem", Path(pasta.name) / "destino"
        self.origem.mkdir()
        self.destino.mkdir()

    def copiados(self):
        return {p.name: p.read_text(encoding="utf-8") for p in self.destino.iterdir()}

    def test_modulo_novo_na_pasta_vai_junto(self):
        for nome in ("forge-check", "forge_git.py", "forge_check_base.py", "forge_check_novo.py", "forge_erros.py", "forge-testes"):
            (self.origem / nome).write_text(nome, encoding="utf-8")
        copiar_forge_check(self.destino, self.origem)
        self.assertEqual(self.copiados(), {n: n for n in ("forge-check", "forge_git.py", "forge_check_base.py", "forge_check_novo.py")})

    def test_sem_origem_copia_os_de_bin(self):
        copiar_forge_check(self.destino)
        esperados = {"forge-check", "forge_git.py", *(p.name for p in BIN.glob("forge_check_*.py"))}
        self.assertGreaterEqual(len(esperados), 3)  # o script, o forge_git e ao menos um módulo: a lista não ficou vazia
        self.assertEqual(self.copiados(), {n: (BIN / n).read_text(encoding="utf-8") for n in esperados})


class CopiaAvulsa(unittest.TestCase):
    def test_copia_avulsa_nova_e_acusada(self):
        for corpo in ('shutil.copy(RAIZ / "bin" / "forge-check", x)', 'shutil.copy2(RAIZ / "bin/forge-check", x)',
                      "shutil.copyfile(ap.FORGE_CHECK, x)", "copy(FORGE_CHECK_M2B, x)", "x.write_bytes(Path(FORGE_CHECK).read_bytes())",
                      "x.write_text(FORGE_CHECK.read_text())",
                      'for n in ("forge-testes", "forge-check"):\n        shutil.copy(BIN / n, x / n)'):
            with self.subTest(corpo):
                self.assertEqual(copias_avulsas(f"def f():\n    {corpo}\n"), ["f"])

    def test_o_que_nao_copia_o_script_nao_e_acusado(self):
        for corpo in ('shutil.copy(RAIZ / "bin" / "forge-testes", x / "forge-check")', 'x.symlink_to(BIN / "forge-check")',
                      'x.write_text("forge-check")', "subprocess.run([FORGE_CHECK])", "copiar_forge_check(x)", "x.copy()",
                      "json.loads(FORGE_CHECK.read_text())", "x.write_bytes(p.read_bytes()[:3])",
                      'for a, b in (("forge-check", 1),):\n        f(a)',
                      'for n in ("forge-testes",):\n        shutil.copy(BIN / n, x / n)'):
            with self.subTest(corpo):
                self.assertEqual(copias_avulsas(f"def f():\n    {corpo}\n"), [])

    def test_so_quem_exige_a_falta_copia_a_mao(self):
        arquivos = [a for a in sorted(TESTES.glob("*.py")) if a.name != "apoio_copia_forge_check.py"]  # o apoio é quem copia
        self.assertGreater(len(arquivos), 100)
        achadas = {f"{a.name}:{funcao}" for a in arquivos for funcao in copias_avulsas(a.read_text(encoding="utf-8"))}
        self.assertEqual(achadas - EXIGEM_A_FALTA, set(), "use copiar_forge_check (tests/apoio_copia_forge_check.py)")
        self.assertEqual(EXIGEM_A_FALTA - achadas, set(), "tire da lista o teste que não copia mais à mão")


if __name__ == "__main__":
    unittest.main()
