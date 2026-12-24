"""O `bin/forge-testes` soma sozinho ao FORGE_CHECK o módulo de teste que usa o script do forge-check (v052 E900.55).

Cada caso roda a cópia do script numa pasta de brinquedo. O caminho do script é montado em partes (`SCRIPT`), para este
módulo não contar, ele próprio, como quem o usa.
"""
import importlib.machinery
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NOME = "forge" + "-check"
SCRIPT = "bin/" + NOME
CITA = f'ALVO = "{SCRIPT}"\n'


class MapaCalculado(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name).resolve()
        (self.dir / "bin").mkdir()
        (self.dir / "tests").mkdir()
        for nome in ("forge-testes", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.dir / "bin" / nome)

    def gravar(self, **textos):
        for modulo, texto in textos.items():
            (self.dir / "tests" / f"{modulo}.py").write_text(texto, encoding="utf-8")

    def carregar(self):
        carregador = importlib.machinery.SourceFileLoader("forge_testes_mapa", str(self.dir / "bin" / "forge-testes"))
        modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_mapa", carregador))
        carregador.exec_module(modulo)
        return modulo

    def calculados(self, **textos):
        self.gravar(**textos)
        return self.carregar().usam_o_forge_check(self.dir)

    def test_quem_cita_o_script_entra_em_cada_forma_do_caminho(self):
        formas = {"test_a": CITA, "test_b": f'X = R / "bin" / "{NOME}"\n', "test_c": f'X = R.joinpath("bin", "{NOME}")\n',
                  "test_d": f"X = BIN / '{NOME}'\n", "test_fora": 'X = BIN / "forge-changelog"\n',
                  "test_outra_pasta": f'X = SBIN / "{NOME}"\n',
                  "test_so_o_nome":f"# o {NOME} é citado sem o caminho\n"}
        self.assertEqual(self.calculados(**formas), ("test_a", "test_b", "test_c", "test_d"))

    def test_quem_importa_quem_usa_entra_em_qualquer_distancia(self):
        achados = self.calculados(test_z=CITA, test_m="from test_z import X\n", test_a="    import test_m\n",
                                  test_fora="import test_outro\n", test_outro="X = 1\n",
                                  test_mencao="# depois do import test_z\n")
        self.assertEqual(achados, ("test_a", "test_m", "test_z"))

    def test_quem_chega_pelo_apoio_entra_e_o_apoio_nao(self):
        achados = self.calculados(apoio_cita=CITA, test_pelo_apoio="from apoio_cita import ALVO\n", test_z=CITA,
                                  apoio_importa="import test_z\n", test_pelo_import="import apoio_importa\n",
                                  apoio_neutro="X = 1\n", test_fora="import apoio_neutro\nimport apoio_ausente\n")
        self.assertEqual(achados, ("test_pelo_apoio", "test_pelo_import", "test_z"))

    def test_quem_so_grava_um_script_falso_fica_fora_e_nao_traz_quem_o_importa(self):
        achados = self.calculados(test_doutor=CITA, test_hook_estado=CITA, test_a="import test_doutor\n",
                                  test_b="import test_hook_estado\n", test_z=CITA)
        self.assertEqual(achados, ("test_z",))

    def test_o_oraculo_fica_fora_e_quem_o_importa_entra(self):  # o oráculo entra em todo plano por oraculos()
        achados = self.calculados(test_oraculo_x=CITA, test_a="import test_oraculo_x\n")
        self.assertEqual(achados, ("test_a",))

    def test_catraca_entra_sem_citar_o_script_e_so_se_existe(self):
        self.assertEqual(self.calculados(test_a="import test_catraca\n"), ())
        self.assertEqual(self.calculados(test_catraca="X = 1\n"), ("test_a", "test_catraca"))

    def test_modulo_novo_entra_no_plano_do_script_sem_editar_a_lista(self):
        self.gravar(test_novo_da_branch=CITA, test_hooks=CITA)  # o test_hooks já está na lista escrita
        f = self.carregar()
        self.assertEqual(f.FORGE_CHECK[-1], "test_novo_da_branch")
        self.assertEqual(len(f.FORGE_CHECK), len(set(f.FORGE_CHECK)), "módulo repetido na lista final")
        for modulo in (*f.FORGE_CHECK, *f.EVALS_DE_FORMA, "test_indice_forge"):  # o plano exige que o arquivo exista
            arquivo = self.dir / "tests" / (modulo.replace(".", "/") + ".py")
            arquivo.parent.mkdir(exist_ok=True)
            arquivo.touch()
        modo, modulos = f.planejar([SCRIPT], self.dir)
        self.assertEqual(modo, "dirigido", modulos)
        self.assertIn("test_novo_da_branch", modulos)

    def test_arquivo_ilegivel_faz_o_script_falhar_com_o_nome_dele(self):
        ambiente = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "PYTHON"))}
        casos = {"test_quebrado.py": lambda p: p.write_bytes(b"\xff\xfe\n"), "apoio_solto.py": lambda p: p.symlink_to("nada")}
        for nome, estragar in casos.items():
            with self.subTest(nome):
                arquivo = self.dir / "tests" / nome
                estragar(arquivo)
                r = subprocess.run([sys.executable, "-I", "bin/forge-testes", "--listar", SCRIPT], cwd=self.dir,
                                   env=ambiente, capture_output=True, text=True, timeout=60)
                arquivo.unlink()
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(r.stdout, "")
                self.assertIn(f"tests/{nome}: ilegível", r.stderr)


if __name__ == "__main__":
    unittest.main()
