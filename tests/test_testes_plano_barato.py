"""O corte do plano local do forge-testes mantém o teste barato que lê o arquivo mudado: o do índice e a classe dos
invariantes (v052 E900.1580).

Carrega o script sem importar outro teste nem apoio: por eles, este módulo entraria no plano de todo diff da ferramenta de conferência."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = "tests/config.json"
INDICE = "test_indice_forge"
INVARIANTES = "test_forge.RegrasInviolaveis"


def modulo_com(testes, inicio="", classe="T"):
    return f"{inicio}\nclass {classe}:\n" + "".join(f"    def test_{i}(self): pass\n" for i in range(testes))


class CorteMantemOBarato(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        carregador = importlib.machinery.SourceFileLoader("forge_testes_barato", str(RAIZ / "bin" / "forge-testes"))
        cls.f = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_barato", carregador))
        carregador.exec_module(cls.f)

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.escrever({f"tests/{INDICE}.py": modulo_com(19), CONFIG: json.dumps({"invariantes": {"regra.txt": ["x"]}}),
                       "tests/test_forge.py": modulo_com(700) + modulo_com(3, classe="RegrasInviolaveis")})

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.raiz / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.raiz / nome).write_text(texto, encoding="utf-8")

    def corte(self, *caminhos):
        return self.f.corte_local(list(caminhos), (), self.raiz)

    def afetados(self, *caminhos):
        """(plano, avisos) do comando inteiro na pasta de brinquedo."""
        self.addCleanup(os.chdir, os.getcwd())
        saida, avisos = io.StringIO(), io.StringIO()
        with (mock.patch.object(self.f, "git", return_value=str(self.raiz)), contextlib.redirect_stdout(saida),
              contextlib.redirect_stderr(avisos)):
            os.chdir(self.raiz)
            self.assertEqual(self.f.main(["--afetados", "--listar", *caminhos]), 0)
        return saida.getvalue().split("dirigido (", 1)[-1].split(")", 1)[0].split(", "), avisos.getvalue()

    def test_arquivo_das_tres_pastas_mantem_o_teste_do_indice(self):
        for caminho in ("bin/forge-novo", "hooks/novo.py", "scripts/novo.sh"):  # novo ou apagado: o arquivo nem existe aqui
            with self.subTest(caminho):
                self.assertEqual(self.corte("solto.txt", caminho), [INDICE])
        self.assertEqual(self.corte("solto.txt", "docs/guia.md", "bin/pasta/x.py"), [])

    def test_raiz_sem_o_teste_do_indice_nao_o_leva(self):
        (self.raiz / "tests" / f"{INDICE}.py").unlink()
        self.assertEqual(self.corte("bin/forge-novo"), [])

    def test_arquivo_com_invariante_ou_a_configuracao_leva_a_classe(self):
        for caminho in ("regra.txt", CONFIG):
            with self.subTest(caminho):
                self.assertEqual(self.corte("solto.txt", caminho), [INVARIANTES])
        self.assertEqual(self.corte("solto.txt"), [])

    def test_configuracao_ilegivel_leva_a_classe(self):
        for texto in ("{", "{}", "[]", '{"invariantes": null}'):
            with self.subTest(texto):
                self.escrever({CONFIG: texto})
                self.assertEqual(self.corte("solto.txt"), [INVARIANTES])
        (self.raiz / CONFIG).unlink()
        self.assertEqual(self.corte("solto.txt"), [INVARIANTES])

    def test_modulo_inteiro_ou_sem_a_classe_dispensa_a_classe(self):
        self.assertEqual(self.corte("regra.txt", "tests/test_forge.py"), ["test_forge"])
        self.escrever({"tests/test_forge.py": modulo_com(700)})
        self.assertEqual(self.corte("regra.txt"), [])

    def test_os_baratos_nao_tiram_vaga_de_ninguem(self):
        limite = self.f.LIMITE_LOCAL
        self.escrever({"tests/test_dono.py": modulo_com(limite, 'COBRE = ("bin/forge-novo", "regra.txt")')})
        self.assertEqual(self.corte("bin/forge-novo", "regra.txt"), ["test_dono", INVARIANTES, INDICE])
        self.escrever({"tests/test_dono.py": modulo_com(limite + 1, 'COBRE = ("bin/forge-novo", "regra.txt")')})  # o limite segue
        self.assertEqual(self.corte("bin/forge-novo", "regra.txt"), [INVARIANTES, INDICE])

    def test_pelo_comando_o_plano_que_cabe_fica_igual_e_o_cortado_leva_os_dois(self):
        cita = 'X = ("regra.txt", "bin/forge-novo")'
        cabe = self.f.LIMITE_LOCAL - 703 - 19  # o test_forge (bin/) e o do índice já entram no plano inteiro
        self.escrever({"tests/test_cita.py": modulo_com(cabe, cita)})
        plano, avisos = self.afetados("regra.txt", "bin/forge-novo")
        self.assertEqual(plano, ["test_cita", "test_forge", INDICE])
        self.assertNotIn("passa do limite", avisos)
        self.escrever({"tests/test_cita.py": modulo_com(cabe + 1, cita)})
        plano, avisos = self.afetados("regra.txt", "bin/forge-novo")
        self.assertEqual(plano, [INVARIANTES, INDICE])
        self.assertIn("passa do limite", avisos)

    def test_a_contagem_le_cada_texto_uma_vez(self):  # o test_forge é grande, e o corte e o aviso o recontam
        solto = ("\nclass A:\n    X = 1\n    def test_a(self):\n        def test_dentro(): pass\n    async def test_b(self): pass\n"
                 "    def ajuda(self): pass\n    class test_C:\n        def test_c(self): pass\n"
                 "def solta():\n    def test_solta(): pass\n")
        self.escrever({"tests/test_x.py": solto})
        self.f.testes_das_classes.cache_clear()
        self.assertEqual(self.f.contar_testes(["test_x"], self.raiz), 3)
        self.assertEqual(self.f.contar_testes(["test_x.A"], self.raiz), 2)
        self.assertEqual(self.f.testes_das_classes.cache_info().misses, 1)
        self.escrever({"tests/test_x.py": solto + modulo_com(1, classe="B")})  # o texto mudou: lê de novo
        self.assertEqual(self.f.contar_testes(["test_x"], self.raiz), 4)

    def test_na_arvore_real_os_dois_casos_do_cartao(self):
        for caminho, baratos in (("bin/forge-testes", {INDICE}), (CONFIG, {INVARIANTES}), ("hooks/_comum.py", {INDICE, INVARIANTES})):
            with self.subTest(caminho):
                self.assertLessEqual(baratos, set(self.f.corte_local([caminho], (), RAIZ)))
                self.assertEqual(self.f.contar_testes([INVARIANTES], RAIZ), 3)


if __name__ == "__main__":
    unittest.main()
