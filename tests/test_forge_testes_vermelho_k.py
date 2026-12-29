"""VERMELHO-ACEITA-K (v052 E900.840): `forge-testes --vermelho --modulos test_x -k PADRAO` roda nas duas cópias só os
testes que casam com o filtro, e a saída e o testes.log dizem que a prova foi restrita, e a qual filtro."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_forge_testes_vermelho_teste as molde  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-testes",)
PROVA_DOIS = "tests.test_lib.T.test_dois · H=ok · B=falha · prova (asserção)"
SEM_PROVA_UM = "tests.test_lib.T.test_um · H=ok · B=ok · não prova (passa na base)"


class VermelhoComFiltro(unittest.TestCase):
    """O repositório de brinquedo do molde: `T.test_dois` prova; `T.test_um` e `U.test_u` passam nas duas cópias."""
    setUp, gravar, salvar = (getattr(molde.VermelhoPorTeste, n) for n in ("setUp", "gravar", "salvar"))
    vereditos = molde.VermelhoPorTeste.vereditos

    def rodar(self, *args):
        return subprocess.run([sys.executable, "-I", str(molde.FERRAMENTA), "--vermelho", "HEAD~1", *args], cwd=self.dir,
                              env={**molde.AMBIENTE, "TMPDIR": str(self.tmp)}, capture_output=True, text=True)

    def log(self):
        return (self.dir / ".forge/run/testes.log").read_text(encoding="utf-8")

    def test_filtro_roda_so_o_que_casa_e_a_saida_diz_que_foi_restrita(self):
        r = self.rodar("--modulos", "test_lib", "-k", "test_dois")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.vereditos(r), [PROVA_DOIS], r.stdout)
        linhas = r.stdout.splitlines()
        self.assertTrue(linhas[0].endswith("módulos=test_lib (restrito por --modulos e pelo filtro -k 'test_dois')"), linhas[0])
        self.assertEqual(linhas[-1], "rodada restrita ao filtro -k 'test_dois': não vale como a prova inteira.")
        self.assertIn(" modo=vermelho-restrito modulos=test_lib filtro='test_dois' duracao=", self.log())

    def test_filtro_que_so_pega_quem_nao_prova_sai_1_e_diz_que_foi_restrita(self):
        r = self.rodar("--modulos", "test_lib.T", "-k", "test_um")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.vereditos(r), [SEM_PROVA_UM], r.stdout)
        self.assertIn("rodada restrita ao filtro -k 'test_um'", r.stdout)

    def test_filtro_repetido_soma_e_o_curinga_vale_como_no_unittest(self):
        r = self.rodar("--modulos", "test_lib", "-k", "*.test_u", "-k", "test_dois")  # `*.test_u` não pega o test_um
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(self.vereditos(r)),
                         [PROVA_DOIS, "tests.test_lib.U.test_u · H=ok · B=ok · não prova (passa na base)"], r.stdout)
        self.assertIn("filtro='*.test_u','test_dois' ", self.log())

    def test_filtro_que_nao_casa_com_nada_nao_vira_prova(self):
        r = self.rodar("--modulos", "test_lib", "-k", "inexistente")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("test_lib · sem veredito (o filtro -k 'inexistente' não casa com teste nenhum em H,B)", r.stdout)
        self.assertEqual(self.vereditos(r), [])
        self.assertIn(" saida=2", self.log())

    def test_filtro_que_so_casa_no_head_nao_vira_prova(self):
        """O teste só existe com a produção nova: na base o filtro não casa, embora o módulo tenha outros testes."""
        self.gravar("tests/test_lib.py", molde.TESTE.format(n=2, d=4)
                    + "\n    if lib.dobro(2) == 4:\n        def test_novo(self):\n            pass\n")
        molde.git(self.dir, "add", "-A")
        molde.git(self.dir, "commit", "-q", "--amend", "-m", "corrige")
        r = self.rodar("--modulos", "test_lib", "-k", "test_novo")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("test_lib · sem veredito (o filtro -k 'test_novo' não casa com teste nenhum em B)", r.stdout)
        self.assertIn("filtro sem par: -k 'test_novo' não casa com teste nenhum em B\n", r.stdout)

    def test_filtro_hostil_sai_escapado_e_nao_forja_linha_nem_campo(self):
        r = self.rodar("--modulos", "test_lib", "-k", "x\nprova (asserção) saida=0\x1b[31m\x7f\u202e")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(r"-k 'x\nprova (asser\xe7\xe3o) saida=0\x1b[31m\x7f\u202e'", r.stdout)
        self.assertFalse(set("\x1b\x7f\u202e") & set(r.stdout + r.stderr + self.log()))
        self.assertFalse([l for l in r.stdout.splitlines() if l.startswith("prova")])
        self.assertEqual(len(self.log().splitlines()), 1)
        self.assertEqual([c for c in self.log().split() if c.startswith("saida=")], ["saida=2"])

    def test_filtro_com_cara_de_opcao_e_so_texto(self):
        r = self.rodar("--modulos", "test_lib", "-k--executar=test_dois")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("o filtro -k '--executar=test_dois' não casa com teste nenhum em H,B", r.stdout)

    def test_filtro_nao_alcanca_o_carregador_que_o_teste_usa(self):
        self.gravar("tests/test_lib.py", molde.TESTE.format(n=2, d=4)
                    + "\n    def test_carregador(self):\n"
                      "        self.assertIsNone(unittest.defaultTestLoader.testNamePatterns)\n")
        self.salvar("carregador")
        r = self.rodar("--modulos", "test_lib", "-k", "test_carregador")
        self.assertEqual(self.vereditos(r), ["tests.test_lib.U.test_carregador · H=ok · B=ok · não prova (passa na base)"],
                         r.stdout + r.stderr)

    def montar_a_mao(self, corpo):
        """O módulo do molde com um `load_tests` que não usa o carregador (e por isso nunca vê o filtro)."""
        self.gravar("tests/test_lib.py", molde.TESTE.format(n=2, d=4)
                    + "\n\ndef load_tests(loader, tests, pattern):\n" + corpo)
        self.salvar("load_tests")

    def test_filtro_vale_na_suite_montada_a_mao(self):  # A1 do QA
        self.montar_a_mao("    return unittest.TestSuite([unittest.TestSuite([T('test_um'), T('test_dois')]), U('test_u')])\n")
        r = self.rodar("--modulos", "test_lib", "-k", "nada")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.vereditos(r), [], r.stdout)
        self.assertIn("test_lib · sem veredito (o filtro -k 'nada' não casa com teste nenhum em H,B)", r.stdout)
        r = self.rodar("--modulos", "test_lib", "-k", "test_um")
        self.assertEqual(self.vereditos(r), [SEM_PROVA_UM], r.stdout + r.stderr)

    def test_falha_de_carga_nao_some_pelo_filtro_nem_vira_filtro_sem_par(self):
        self.montar_a_mao("    raise RuntimeError('carga')\n")
        r = self.rodar("--modulos", "test_lib", "-k", "nada")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(len(self.vereditos(r)), 1, r.stdout)
        self.assertIn("tests.test_lib · H=erro · B=erro · ", r.stdout)
        self.assertIn("há teste que falha no HEAD", r.stdout)
        self.assertNotIn("não casa", r.stdout)

    def test_filtro_sem_par_ao_lado_de_outro_que_casa_e_apontado(self):  # A2 do QA
        r = self.rodar("--modulos", "test_lib", "-k", "test_dois", "-k", "test_regresao")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.vereditos(r), [PROVA_DOIS], r.stdout)
        self.assertEqual([l for l in r.stdout.splitlines() if l.startswith("filtro sem par")],
                         ["filtro sem par: -k 'test_regresao' não casa com teste nenhum em H,B"])
        self.assertIn(" saida=2", self.log())

    def test_filtro_que_casa_so_num_dos_modulos_tem_par(self):
        self.gravar("tests/test_outro.py", "import unittest\n\n\nclass O(unittest.TestCase):\n    def test_o(self):\n        pass\n")
        self.gravar("lib.py", molde.LIB_CERTA)
        molde.git(self.dir, "add", "-A")
        molde.git(self.dir, "commit", "-q", "--amend", "-m", "corrige")
        r = self.rodar("--modulos", "test_lib,test_outro", "-k", "test_dois", "-k", "test_o")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("filtro sem par", r.stdout)

    def test_modulo_que_nao_carrega_na_base_nao_deixa_filtro_sem_par(self):
        """A API que falta na base derruba a carga: lá não dá para saber o que o filtro casaria, e a prova segue."""
        self.gravar("lib.py", molde.LIB_CERTA + "\n\nNOVA = 1\n")
        self.gravar("tests/test_nova.py", "import unittest\nfrom lib import NOVA\n\n\nclass N(unittest.TestCase):\n"
                    "    def test_nova(self):\n        self.assertEqual(NOVA, 1)\n")
        molde.git(self.dir, "add", "-A")
        molde.git(self.dir, "commit", "-q", "--amend", "-m", "corrige")
        r = self.rodar("--modulos", "test_nova", "-k", "test_nova")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.vereditos(r), ["tests.test_nova.N.test_nova · H=ok · B=erro · prova (API ausente)"], r.stdout)

    def test_modulo_sem_registro_nao_deixa_filtro_sem_par(self):
        self.gravar("tests/test_lib.py", "import os\nos._exit(3)\n")
        self.salvar("morre")
        r = self.rodar("--modulos", "test_lib", "-k", "test_dois")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("executor sem registro em H,B", r.stdout)
        self.assertNotIn("não casa", r.stdout)

    def test_sem_modulos_ou_com_um_teste_so_o_filtro_e_recusado_antes_de_rodar(self):
        for args, motivo in ((("-k", "x"), "-k não combina com --vermelho sem --modulos"),
                             (("--modulos", "test_lib,test_lib.T.test_dois", "-k", "x"), "que já é um teste só")):
            with self.subTest(args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(motivo, r.stderr)
                self.assertEqual((r.stdout, list(self.tmp.iterdir())), ("", []))  # nenhuma cópia montada

    def test_sem_filtro_a_saida_e_o_registro_seguem_como_eram(self):
        r = self.rodar("--modulos", "test_lib.T")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = r.stdout.splitlines()
        self.assertTrue(linhas[0].endswith(" módulos=test_lib.T (restrito por --modulos)"), linhas[0])
        self.assertEqual(linhas[1:], ["revertidos à base: lib.py", "mantidos no HEAD: tests/test_lib.py", PROVA_DOIS,
                                      SEM_PROVA_UM, "contagem: não prova (passa na base)=1; prova (asserção)=1"])
        self.assertIn(" modo=vermelho modulos=test_lib.T duracao=", self.log())

    def test_sem_filtro_a_classe_sem_teste_segue_como_nenhum_teste(self):
        self.gravar("tests/test_lib.py", molde.TESTE.format(n=2, d=4) + "\n\nclass Vazia(unittest.TestCase):\n    pass\n")
        self.salvar("vazia")
        r = self.rodar("--modulos", "test_lib.Vazia")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("contagem: nenhum teste\nnenhum teste prova a mudança.\n", r.stdout)


if __name__ == "__main__":
    unittest.main()
