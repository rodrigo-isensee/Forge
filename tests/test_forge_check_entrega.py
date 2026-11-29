"""ENTREGA-ESCOPO-SPEC-N (v048 E14.505): a conferência da entrega não acusa como fora do declarado a spec `<slug>-N.json` da regra dos
8 mutantes, o fragmento `changelog.d/*.md` apagado pela branch de marca e o caso `tests/hooks/<pasta>/*.json` de um teste declarado
que lê a pasta. Nada além disso fica isento. Repositório temporário (o de `test_selo_e_entrega`)."""
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_selo_e_entrega import Repositorio, fc  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

TESTE_QUE_LE = 'FIXTURES = Path(__file__).parent / "hooks"\nPASTA = FIXTURES / "conformidade"\n'
TESTE_DE_TODAS = 'FIXTURES = Path(__file__).parent / "hooks"\nTODAS = sorted(FIXTURES.glob("*/*.json"))\n'
# A1 da segurança (PR 1032): formas que citam "hooks" e a pasta sem ler tests/hooks/<pasta>/ (sondas S1 a S3).
NAO_LEEM = {"chave do manifesto": 'MANIFESTO = {"hooks": "./hooks/hooks.json"}\nself.commit("parecer")\n',
            "hooks/ da raiz": 'HOOKS = RAIZ / "hooks"\nself.hook("pesado")\n',
            "parent.parent": 'H = Path(__file__).resolve().parent.parent / "hooks"\nrodar_hook("pesado")\n'}


def brief_com(*arquivos):
    return "## Entregar\n- o item (E1)\n- arquivos: " + ", ".join(arquivos) + "\n"


class PelaConferencia(Repositorio):
    """A conferência inteira (`entrega --pedido`), no brief selado da etapa codigo."""

    def conferir(self, arquivos, novos):
        self.brief(arquivos=arquivos)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        for rel, texto in novos.items():
            self.gravar(rel, texto)
        self.entregar(*novos)
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo", "--sem-gravar")

    def test_spec_n_do_slug_declarado_conta_como_declarada(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/mutantes/x.json",
                                  {"tests/mutantes/x.json": "{}\n", "tests/mutantes/x-2.json": "{}\n"})
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: ok (declarado no brief: tests/mutantes/x.json (spec -N)) "tests/mutantes/x-2.json"', saida)

    def test_spec_n_de_outro_slug_segue_fora(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/mutantes/x.json", {"tests/mutantes/y-2.json": "{}\n"})
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora do declarado no brief "tests/mutantes/y-2.json"', saida)

    def test_caso_do_teste_declarado_conta_e_o_de_outra_pasta_segue_fora(self):
        rc, saida = self.conferir("bin/app, docs/notas/, tests/test_h.py",
                                  {"tests/test_h.py": TESTE_QUE_LE, "tests/hooks/conformidade/a.json": "{}\n",
                                   "tests/hooks/vigia/b.json": "{}\n"})
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: ok (declarado no brief: tests/test_h.py (caso do teste declarado)) "tests/hooks/conformidade/a.json"', saida)
        self.assertIn('escopo: fora do declarado no brief "tests/hooks/vigia/b.json"', saida)


class Realinhados(Repositorio):
    """`escopo_declarado` com a raiz e o head: cada regra isenta só o seu caso."""

    def declarado(self, brief, branch="melhoria/x", com_head=True, head=None):
        self.assertIn("head", inspect.signature(fc.escopo_declarado).parameters, "escopo_declarado sem a raiz e o head")
        head = head or self.git("rev-parse", "HEAD")
        return fc.escopo_declarado(brief, branch, *((str(self.proj), head) if com_head else ()))

    def commitar(self, arquivos, apagar=()):
        for rel, texto in arquivos.items():
            self.gravar(rel, texto)
        if arquivos:
            self.git("add", *arquivos)
        if apagar:
            self.git("rm", "-q", *apagar)
        return self.commit("trabalho")

    def test_fragmento_apagado_pela_marca_conta_com_o_changelog_declarado(self):
        self.commitar({"changelog.d/a.md": "- a\n", "changelog.d/b.md": "- b\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        casa = self.declarado(brief_com("CHANGELOG.md"), "melhoria/marca-1.2.3")
        self.assertEqual(casa("changelog.d/a.md"), "CHANGELOG.md (fragmento apagado pela marca)")
        self.assertIsNone(casa("changelog.d/b.md"))  # o fragmento que segue no head não é o apagado
        self.assertIsNone(casa("changelog.d/sub/c.md"))

    def test_fragmento_apagado_fora_da_marca_ou_sem_changelog_segue_fora(self):
        self.commitar({"changelog.d/a.md": "- a\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        self.assertIsNone(self.declarado(brief_com("CHANGELOG.md"))("changelog.d/a.md"))
        self.assertIsNone(self.declarado(brief_com("bin/app"), "melhoria/marca-1.2.3")("changelog.d/a.md"))

    def test_git_que_falha_nao_isenta_o_fragmento(self):  # A2 do review: head que não existe, o ls-tree sai 128 com saída vazia
        self.commitar({"changelog.d/b.md": "- b\n"})
        casa = self.declarado(brief_com("CHANGELOG.md"), "melhoria/marca-1.2.3", head="0" * 40)
        self.assertIsNone(casa("changelog.d/a.md"))

    def test_sem_raiz_e_head_so_vale_a_spec_n(self):
        self.commitar({"changelog.d/a.md": "- a\n"})
        self.commitar({}, apagar=["changelog.d/a.md"])
        casa = self.declarado(brief_com("CHANGELOG.md", "tests/mutantes/x.json"), "melhoria/marca-1.2.3", com_head=False)
        self.assertIsNone(casa("changelog.d/a.md"))
        self.assertEqual(casa("tests/mutantes/x-3.json"), "tests/mutantes/x.json (spec -N)")
        self.assertIsNone(casa("tests/mutantes/x-a.json"))

    def test_caso_de_teste_que_le_todas_as_pastas(self):
        self.commitar({"tests/test_h.py": TESTE_DE_TODAS})
        casa = self.declarado(brief_com("tests/test_h.py"))
        self.assertEqual(casa("tests/hooks/vigia/b.json"), "tests/test_h.py (caso do teste declarado)")
        self.assertIsNone(casa("tests/hooks/vigia/sub/b.json"))

    def test_caso_de_teste_que_nao_le_a_pasta_ou_nao_declarado_segue_fora(self):
        self.commitar({"tests/test_h.py": 'PASTA = "conformidade"\n', "tests/test_g.py": TESTE_QUE_LE, "tests/apoio.py": TESTE_QUE_LE})
        self.assertIsNone(self.declarado(brief_com("tests/apoio.py"))("tests/hooks/conformidade/a.json"))  # não é teste declarado
        self.assertIsNone(self.declarado(brief_com("tests/test_h.py"))("tests/hooks/conformidade/a.json"))  # sem a pasta dos casos
        self.assertIsNone(self.declarado(brief_com("bin/app"))("tests/hooks/conformidade/a.json"))  # o teste que lê não está declarado
        self.assertIsNone(self.declarado(brief_com("tests/test_g.py"))("tests/hooks/vigia/a.json"))  # lê outra pasta

    def test_le_a_pasta_de_casos(self):
        self.assertTrue(fc.le_a_pasta_de_casos(TESTE_QUE_LE, "conformidade"))
        self.assertTrue(fc.le_a_pasta_de_casos('x = "tests/hooks/vigia/a.json"\nFIXTURES = 1\n', "vigia"))
        self.assertFalse(fc.le_a_pasta_de_casos(TESTE_QUE_LE, "vigia"))
        self.assertFalse(fc.le_a_pasta_de_casos('PASTA = "conformidade"\n', "conformidade"))
        self.assertTrue(fc.le_a_pasta_de_casos('F = RAIZ / "tests" / "hooks"\nP = "pesado"\n', "pesado"))
        self.assertTrue(fc.le_a_pasta_de_casos('F = Path(__file__).resolve().parent / "hooks"\nP = "pesado"\n', "pesado"))

    def test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora(self):
        for forma, fonte in NAO_LEEM.items():
            with self.subTest(forma):
                pasta = "parecer" if "parecer" in fonte else "pesado"
                self.assertFalse(fc.le_a_pasta_de_casos(fonte, pasta))
                self.commitar({"tests/test_h.py": fonte})
                self.assertIsNone(self.declarado(brief_com("tests/test_h.py"))(f"tests/hooks/{pasta}/qualquer.json"))


if __name__ == "__main__":
    unittest.main()
