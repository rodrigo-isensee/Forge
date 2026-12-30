"""FORGE-TESTES-AFETADOS-DEIXA-DE-FORA-TESTE-BARATO (v049 E1.983): o plano reduzido do `--afetados` (acima de
LIMITE_LOCAL) sempre leva o test_ambiente_git, barato, quando o diff toca arquivo de bin/, hooks/ ou scripts/ que roda
git; o #1132 só o viu vermelho no CI. Sem duplicar e sem mudar o núcleo nem a regra do MAPA do `corte_local`."""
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
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
CUSTO = ("test_hooks_volta_corpus",)


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_testes_corte_barato", str(FERRAMENTA))
    spec = importlib.util.spec_from_loader("forge_testes_corte_barato", carregador)
    modulo = importlib.util.module_from_spec(spec)
    carregador.exec_module(modulo)
    return modulo


def modulo_com(testes):
    corpo = "".join(f"    def test_{i}(self):\n        pass\n\n" for i in range(testes))
    return f"import unittest\n\n\nclass T(unittest.TestCase):\n{corpo}"


class Brinquedo(unittest.TestCase):
    """Raiz de brinquedo: o teste barato com 20 testes, o de custo e o núcleo de bin/forge-fechar."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz, True)
        for pasta in ("bin", "hooks", "scripts", "tests", "docs"):
            (self.raiz / pasta).mkdir()
        self.escrever({"tests/test_ambiente_git.py": modulo_com(20), "tests/test_hooks_volta_corpus.py": modulo_com(1),
                       "tests/test_fechar.py": modulo_com(3),
                       "bin/forge-fechar": 'import subprocess\nsubprocess.run(["git", "push", "origin", "x"])\n'})

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.raiz / nome).write_text(texto, encoding="utf-8")

    def corte(self, *caminhos):
        return self.f.corte_local(list(caminhos), CUSTO, self.raiz)


class CorteLevaOBarato(Brinquedo):
    def test_diff_em_bin_que_roda_git_leva_o_barato_e_so_ele_a_mais(self):  # ataque 1
        com = self.corte("bin/forge-fechar")
        self.assertEqual(com, ["test_ambiente_git", "test_fechar", "test_hooks_volta_corpus"])
        self.assertEqual(self.f.contar_testes(com, self.raiz), 24)  # 20 do barato + 3 + 1: sobe só o dele
        (self.raiz / "tests" / "test_ambiente_git.py").unlink()
        self.assertEqual(self.corte("bin/forge-fechar"), ["test_fechar", "test_hooks_volta_corpus"])

    def test_hooks_e_scripts_que_rodam_git_tambem(self):  # git em lista do Python e em comando do shell
        self.escrever({"hooks/vigia.py": 'subprocess.run(("git", "status"))\n',
                       "scripts/envio.sh": '#!/bin/sh\nset -e\nsha=$(git rev-parse HEAD)\n'})
        for caminho in ("hooks/vigia.py", "scripts/envio.sh"):
            with self.subTest(caminho=caminho):
                self.assertIn("test_ambiente_git", self.corte(caminho))

    def test_diff_so_em_docs_nao_leva(self):  # ataque 2, mesmo com o texto de git na doc
        self.escrever({"docs/guia.md": 'Rode `git push`: subprocess.run(["git", "push"])\n'})
        self.assertNotIn("test_ambiente_git", self.corte("docs/guia.md"))

    def test_arquivo_de_bin_que_nao_roda_git_nao_leva(self):  # ataque 7
        self.escrever({"bin/forge-eco": "#!/bin/sh\necho digit\n# legit: nenhum comando\n"})
        self.assertNotIn("test_ambiente_git", self.corte("bin/forge-eco"))

    def test_o_barato_no_diff_aparece_uma_vez(self):  # ataque 3
        plano = self.corte("bin/forge-fechar", "tests/test_ambiente_git.py")
        self.assertEqual(plano.count("test_ambiente_git"), 1)
        self.assertEqual(plano, ["test_ambiente_git", "test_fechar", "test_hooks_volta_corpus"])

    def test_sem_o_arquivo_do_barato_fica_de_fora_sem_excecao(self):  # ataque 4
        (self.raiz / "tests" / "test_ambiente_git.py").unlink()
        self.assertEqual(self.corte("bin/forge-fechar"), ["test_fechar", "test_hooks_volta_corpus"])

    def test_arquivo_apagado_ou_ilegivel_no_diff_nao_derruba(self):  # o diff que apaga o bin, ou binário
        (self.raiz / "bin" / "forge-binario").write_bytes(b"\xff\xfe git push \x00")
        for caminho in ("bin/forge-apagado", "bin/forge-binario"):
            with self.subTest(caminho=caminho):
                self.assertNotIn("test_ambiente_git", self.corte(caminho))

    def test_a_regra_do_mapa_nao_muda(self):  # ataque 5: o barato entra depois da regra, sem tirar vaga dela
        # Núcleo de bin/forge-fechar: test_fechar (500) + o custo (1); o test_forge_check_pr (499) só da regra do MAPA
        # enche o limite de 1000: com o barato antes da regra (521 + 499), ela perderia a vaga.
        self.escrever({"tests/test_fechar.py": modulo_com(500), "tests/test_forge_check_pr.py": modulo_com(499)})
        com = self.corte("bin/forge-fechar")
        self.assertEqual(com, ["test_ambiente_git", "test_fechar", "test_forge_check_pr", "test_hooks_volta_corpus"])
        (self.raiz / "tests" / "test_ambiente_git.py").unlink()
        self.assertEqual(sorted(set(com) - {"test_ambiente_git"}), self.corte("bin/forge-fechar"))


DA_FONTE = {"test_forge.NeutralidadeDoNucleo", "test_forge.SaidaSanitizada", "test_forge.TmpdirComRecuo"}
DO_MAPA = "test_testes_tocados.MapaDoForgeCheck"


class CorteLevaAsClassesDeFonte(Brinquedo):
    """FORGE-TESTES-MAPA-E-EQUIVALENTE (v052 E900.544): o corte mantém as classes que varrem a fonte, sem o módulo inteiro;
    8 falhas do CI de 24/12 a 28/12 estavam nelas e fora do plano local."""

    def setUp(self):
        super().setUp()
        classes = "".join(f"\n\nclass {c.split('.')[1]}(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                          for c in sorted(DA_FONTE))
        self.escrever({"tests/test_forge.py": modulo_com(700) + classes,
                       "tests/test_testes_tocados.py": modulo_com(1).replace("class T(", "class MapaDoForgeCheck("),
                       "tests/test_outro.py": modulo_com(1)})

    def test_diff_em_pasta_varrida_leva_cada_classe_do_test_forge(self):
        for caminho in ("bin/forge-eco", "scripts/jarvis", "skills/esperar-estado/SKILL.md", "docs/guia.md"):
            plano = self.corte("solto.txt", caminho)  # basta um caminho do diff na pasta varrida
            for classe in sorted(DA_FONTE):
                with self.subTest(caminho=caminho, classe=classe):
                    self.assertIn(classe, plano)
            self.assertNotIn("test_forge", plano)
            self.assertNotIn(DO_MAPA, plano)

    def test_diff_em_teste_ou_spec_leva_a_classe_do_mapa_do_forge_check(self):
        for caminho in ("tests/test_outro.py", "tests/mutantes/x.json"):
            with self.subTest(caminho=caminho):
                plano = self.corte("solto.txt", caminho)
                self.assertIn(DO_MAPA, plano)
                self.assertFalse(DA_FONTE & set(plano))

    def test_diff_fora_nao_traz_nenhuma(self):
        for caminho in ("solto.txt", ".github/workflows/ci.yml", "tests/dados/x.txt"):
            with self.subTest(caminho=caminho):
                self.assertFalse((DA_FONTE | {DO_MAPA}) & set(self.corte(caminho)))

    def test_modulo_inteiro_no_plano_dispensa_a_classe(self):
        plano = self.corte("bin/forge-eco", "tests/test_forge.py", "tests/test_testes_tocados.py")
        self.assertLessEqual({"test_forge", "test_testes_tocados"}, set(plano))
        self.assertFalse((DA_FONTE | {DO_MAPA}) & set(plano))

    def test_classe_que_o_modulo_nao_tem_fica_de_fora(self):  # senão o unittest reprovaria por nome inexistente
        self.escrever({"tests/test_forge.py": modulo_com(1), "tests/test_testes_tocados.py": modulo_com(1)})
        self.assertFalse((DA_FONTE | {DO_MAPA}) & set(self.corte("bin/forge-eco", "tests/test_outro.py")))

    def test_as_quatro_existem_no_repositorio(self):  # a classe renomeada sumiria do corte em silêncio
        plano = set(self.f.corte_local(["skills/esperar-estado/SKILL.md", "tests/test_changelog.py"], (), RAIZ))
        self.assertLessEqual(DA_FONTE | {DO_MAPA}, plano)


class MapaLevaQuemLeOArquivo(unittest.TestCase):
    """FORGE-TESTES-MAPA-E-EQUIVALENTE (v052 E900.801): os três módulos leem o arquivo mudado e faltavam no plano dele."""

    def conferir(self, caminho, *modulos):
        f = carregar()
        planos = {"dirigido": f.planejar([caminho], RAIZ)[1], "corte local": f.corte_local([caminho], CUSTO, RAIZ)}
        for nome, plano in planos.items():
            for modulo in modulos:
                with self.subTest(plano=nome, modulo=modulo):
                    self.assertIn(modulo, plano)

    def test_forge_mutante_leva_o_prazo_do_diario_e_a_suite_em_partes(self):
        self.conferir("bin/forge-mutante", "test_diario_mutantes_prazo", "test_suite_partes")

    def test_forge_changelog_leva_as_contagens_da_release(self):
        self.conferir("bin/forge-changelog", "test_changelog_contagens")


class PeloComando(Brinquedo):
    """Ataque 6: o comando inteiro diz o limite e o que rodou, com o barato na lista do plano."""

    def test_afetados_acima_do_limite_lista_o_barato(self):
        shutil.copy2(FERRAMENTA, self.raiz / "bin" / "forge-testes")
        shutil.copy2(RAIZ / "bin" / "forge_apoio_testes.py", self.raiz / "bin" / "forge_apoio_testes.py")
        shutil.copy2(RAIZ / "bin" / "forge_semaforo.py", self.raiz / "bin" / "forge_semaforo.py")
        copiar_forge_check(self.raiz / "bin")  # o git protegido (E1.3700)
        self.escrever({"tests/test_grande.py": modulo_com(1200).replace("import unittest",
                                                                       'import unittest\nX = "bin/forge-fechar"')})
        env = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON", "FORGE_"))},
                              "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        subprocess.run(["git", "init", "-q"], cwd=self.raiz, env=env, check=True)
        r = subprocess.run([sys.executable, "-I", "bin/forge-testes", "--afetados", "--listar", "bin/forge-fechar"],
                           cwd=self.raiz, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        plano = r.stdout.splitlines()[0].split("dirigido (", 1)[1].split(")", 1)[0].split(", ")
        self.assertEqual(plano, ["test_ambiente_git", "test_fechar"])  # sem tests/catraca.py, sem o teste de custo
        self.assertIn("passa do limite local de 1000: roda só a catraca, o teste de custo e os testes do arquivo mudado"
                      " (23 testes;", r.stderr)
        self.assertIn("em 1 módulos cortados: test_grande.", r.stderr)


if __name__ == "__main__":
    unittest.main()
