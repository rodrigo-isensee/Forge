"""O `bin/forge-testes` soma sozinho ao FORGE_CHECK o módulo de teste que usa o script do forge-check (v052 E900.55), e
ao plano de cada caminho o módulo que o declara em `COBRE` (v052 E900.93).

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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
NOME = "forge" + "-check"
SCRIPT = "bin/" + NOME
CITA = f'ALVO = "{SCRIPT}"\n'


class Brinquedo(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name).resolve()
        (self.dir / "bin").mkdir()
        (self.dir / "tests").mkdir()
        for nome in ("forge-testes", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.dir / "bin" / nome)
        copiar_forge_check(self.dir / "bin")  # E1.3700: o git protegido

    def gravar(self, **textos):
        for modulo, texto in textos.items():
            (self.dir / "tests" / f"{modulo}.py").write_text(texto, encoding="utf-8")

    def carregar(self):
        carregador = importlib.machinery.SourceFileLoader("forge_testes_mapa", str(self.dir / "bin" / "forge-testes"))
        modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_mapa", carregador))
        carregador.exec_module(modulo)
        return modulo


class MapaCalculado(Brinquedo):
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


COM_REGRA, SEM_REGRA = "bin/forge-novo", "bin/forge-solto"  # o primeiro, pela convenção: tem o teste com o nome dele


class Cobre(Brinquedo):
    """O módulo de teste declara em `COBRE` os caminhos que cobre e entra no plano deles."""

    def preparar(self, **textos):
        self.gravar(**{"test_forge": "", "test_testes_tocados": "", "test_forge_novo": "", **textos})
        return self.carregar()

    def dirigido(self, *modulos):
        return "dirigido", sorted(modulos)

    def test_o_declarado_soma_ao_plano_do_caminho_com_regra_sem_rodar_o_modulo(self):
        f = self.preparar(test_dono=f'COBRE = ("{COM_REGRA}", "LEIAME.txt")\nraise SystemExit("importado")\n',
                          test_de_outro='COBRE = ("bin/forge-de-outro",)\n')
        self.assertEqual(f.planejar([COM_REGRA], self.dir), self.dirigido("test_dono", "test_forge", "test_forge_novo"))
        self.assertIn("test_dono", f.planejar_afetados([COM_REGRA], self.dir)[0])

    def test_sem_regra_a_declaracao_vale_como_regra_em_bin_hooks_e_scripts(self):
        f = self.preparar(test_dono=f'COBRE = ("{SEM_REGRA}", "scripts/solto.sh")\n')
        self.assertEqual(f.planejar([SEM_REGRA], self.dir), self.dirigido("test_dono", "test_forge"))
        self.assertEqual(f.planejar(["scripts/solto.sh"], self.dir),
                         self.dirigido("test_dono", "test_forge", "test_testes_tocados"))
        self.assertEqual(f.planejar(["bin/forge-sem-dono"], self.dir)[0], "completo")

    def test_fora_das_tres_pastas_e_na_excecao_da_convencao_segue_a_suite_completa(self):
        excecoes = sorted(self.preparar().SEM_CONVENCAO)
        self.assertGreaterEqual(len(excecoes), 4)
        caminhos = ("LEIAME.txt", "bin/sub/solto", *excecoes)
        f = self.preparar(test_dono=f"COBRE = {caminhos!r}\n")
        for caminho in caminhos:
            with self.subTest(caminho):
                self.assertEqual(f.planejar([caminho], self.dir), ("completo", [f"{caminho} sem mapa"]))

    def test_o_caminho_pedido_sem_mapa_roda_quem_o_declara(self):
        f = self.preparar(test_dono='COBRE = ("LEIAME.txt",)\n')
        (self.dir / "LEIAME.txt").touch()
        sem_mapa = []
        self.assertEqual(f.planejar(["LEIAME.txt"], self.dir, sem_mapa), self.dirigido("test_dono"))
        self.assertEqual(sem_mapa, ["LEIAME.txt"])

    def test_o_malformado_entra_em_todo_plano_e_nao_vale_como_regra(self):
        formas = {"sem a vírgula": 'COBRE = ("bin/x")', "lista": 'COBRE = ["bin/x"]', "nome na tupla": "COBRE = (ALVO,)",
                  "número na tupla": 'COBRE = ("bin/x", 1)', "soma": 'COBRE = ("bin/x",) + OUTROS',
                  "duas vezes": 'COBRE = ("bin/x",)\nCOBRE = ("bin/y",)', "aumentada": 'COBRE = ("bin/x",)\nCOBRE += ("bin/y",)',
                  "dois alvos": 'COBRE = ALVOS = ("bin/x",)', "anotada": 'COBRE: tuple = ("bin/x",)',
                  "numa condição": 'if True:\n    COBRE = ("bin/x",)', "o ast não lê": 'COBRE = ("bin/x",)\ndef (',
                  "byte nulo": 'COBRE = ("bin/x",)\0'}
        for forma, texto in formas.items():
            with self.subTest(forma):
                f = self.preparar(test_torto=texto + "\n")
                self.assertEqual(f.planejar([COM_REGRA], self.dir), self.dirigido("test_forge", "test_forge_novo", "test_torto"))
                self.assertIn("test_torto", f.planejar_afetados([COM_REGRA], self.dir)[0])
                self.assertEqual(f.planejar([SEM_REGRA], self.dir), ("completo", [f"{SEM_REGRA} sem mapa"]))

    def test_so_a_atribuicao_declara(self):
        f = self.preparar(test_texto=f"# COBRE = ('{COM_REGRA}',)\nX = 'COBRE'\n", test_le="import outro\nX = outro.COBRE\n",
                          test_quebrado="def (\n", test_vazio="COBRE = ()\n", test_usa='COBRE = ("bin/x",)\nX = COBRE\n')
        self.assertEqual(f.planejar([COM_REGRA], self.dir), self.dirigido("test_forge", "test_forge_novo"))

    def test_quem_importa_o_declarado_vem_junto_no_plano_do_hook(self):
        gancho = "hooks/novo.py"
        f = self.preparar(test_dono=f'COBRE = ("{gancho}",)\n', test_filho="import test_dono\n")
        for modulo in f.RODAM_OS_HOOKS:  # o plano exige que o arquivo exista
            arquivo = f.arquivo_do_modulo(modulo, self.dir)
            arquivo.parent.mkdir(exist_ok=True)
            arquivo.touch()
        self.assertEqual(f.planejar([gancho], self.dir), self.dirigido(*f.RODAM_OS_HOOKS, "test_dono", "test_filho"))
        self.assertLessEqual({"test_dono", "test_filho"}, set(f.planejar_afetados([gancho], self.dir)[0]))


def com_testes(quantos, inicio="", classe="T"):
    return f"{inicio}\nclass {classe}:\n" + "".join(f"    def test_{i}(self): pass\n" for i in range(quantos))


# Roda o comando inteiro e escreve no stderr uma linha MONTOU a cada plano dos afetados que ele monta.
CONTA_OS_PLANOS = """
import importlib.machinery, importlib.util, sys
carregador = importlib.machinery.SourceFileLoader("forge_testes_conta", "bin/forge-testes")
f = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_conta", carregador))
carregador.exec_module(f)
original = f.planejar_afetados
def contado(*args, **kwargs):
    print("MONTOU", file=sys.stderr)
    return original(*args, **kwargs)
f.planejar_afetados = contado
sys.exit(f.main(sys.argv[1:]))
"""


class CobreNoCorte(Brinquedo):
    """Acima do limite local, o `--afetados` conta o `COBRE` como a regra do mapa: entra depois dela, só enquanto cabe."""

    def rodar(self, *comando):
        ambiente = sem_git_herdado({k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "PYTHON"))},
                                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        subprocess.run(["git", "init", "-q"], cwd=self.dir, env=ambiente, check=True)
        r = subprocess.run([sys.executable, "-I", *comando], cwd=self.dir, env=ambiente, capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def afetados(self, caminho=COM_REGRA, comando=("bin/forge-testes",), **textos):
        """(plano, avisos) do comando inteiro para o caminho; o de COM_REGRA leva o test_forge_novo dele."""
        self.gravar(**textos)
        r = self.rodar(*comando, "--afetados", "--listar", caminho)
        return r.stdout.split("dirigido (", 1)[1].split(")", 1)[0].split(", "), r.stderr

    def test_o_plano_sem_o_cobre_so_e_montado_se_alguem_declara_o_caminho(self):
        for declara, planos, roda in (("", 1, "só a catraca"), ('COBRE = ("bin/forge-de-outro",)', 1, "só a catraca"),
                                      (f'COBRE = ("{COM_REGRA}",)', 2, "só a catraca"),  # o texto dele também cita o caminho
                                      ('COBRE = "bin/x"', 2, "o plano sem o COBRE")):
            with self.subTest(declara):
                _, avisos = self.afetados(comando=("-c", CONTA_OS_PLANOS), test_forge_novo=com_testes(1),
                                          test_cita=com_testes(1000 if planos == 1 else 900, f'X = "{COM_REGRA}"'),
                                          test_dono=com_testes(200, declara))
                self.assertEqual(avisos.count("MONTOU"), planos)
                self.assertIn(f"passa do limite local de 1000: roda {roda}", avisos)

    def test_as_varreduras_nao_ocupam_vaga_no_limite(self):
        varredura = "test_testes_tocados.CobreDeclarado"
        for cita, plano in ((998, ["test_cita", "test_mudado", varredura]),  # 999 testes, mais os 2 da varredura
                            (999, ["test_cita", "test_mudado", varredura]),  # 1.000, o limite exato
                            (1000, ["test_mudado", varredura])):
            with self.subTest(cita=cita):
                achado, avisos = self.afetados("tests/test_mudado.py", test_mudado=com_testes(1),
                                               test_cita=com_testes(cita, 'X = "tests/test_mudado.py"'),
                                               test_testes_tocados=com_testes(2, classe="CobreDeclarado"))
                self.assertEqual(achado, plano)
                self.assertEqual("passa do limite local" in avisos, cita == 1000)

    def test_a_ajuda_mostra_a_forma_do_cobre_e_os_dois_cortes(self):
        ajuda = " ".join(self.rodar("bin/forge-testes", "--help").stdout.split())
        self.assertIn('COBRE = ("bin/forge-x",)', ajuda)
        self.assertIn("acima de 1000 testes, só o essencial, ou o plano sem o COBRE, se só ele passa do limite", ajuda)

    def test_o_malformado_de_outro_modulo_nao_tira_quem_ja_rodava(self):
        for cita, torto, plano in ((900, 200, ["test_cita", "test_forge_novo"]),  # o malformado não cabe: só ele sai
                                   (999, 1, ["test_cita", "test_forge_novo"]),  # o plano sem o COBRE no limite exato
                                   (1000, 1, ["test_forge_novo", "test_torto"])):  # sem o COBRE já passava: o corte de sempre
            with self.subTest(cita=cita):
                achado, avisos = self.afetados(test_forge_novo=com_testes(1), test_cita=com_testes(cita, f'X = "{COM_REGRA}"'),
                                               test_torto=com_testes(torto, 'COBRE = "bin/x"'))
                self.assertEqual(achado, plano)
                self.assertIn("passa do limite local de 1000: roda " + ("só a catraca" if cita == 1000 else "o plano sem o COBRE"),
                              avisos)
                self.assertIn("em 1 módulos cortados: " + ("test_cita." if cita == 1000 else "test_torto."), avisos)

    def test_o_declarado_fica_enquanto_cabe_e_o_aviso_diz_por_que_sai(self):
        declara = f'COBRE = ("{COM_REGRA}",)'
        for dono, plano in ((999, ["test_dono", "test_forge_novo"]), (1000, ["test_forge_novo"])):
            with self.subTest(dono=dono):
                achado, avisos = self.afetados(test_forge_novo=com_testes(1), test_dono=com_testes(dono, declara),
                                               test_cita=com_testes(500, f'X = "{COM_REGRA}"'))
                self.assertEqual(achado, plano)
                self.assertIn("Quem declara o caminho em COBRE entra depois da regra do mapa, só enquanto cabe no limite.", avisos)


if __name__ == "__main__":
    unittest.main()
