"""BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, I-054 (v052 E900.1889): o papel da segurança "Não altera código de produção nem workflow: propõe", e
o hook `conformidade` não barra essa escrita. O brief de código ou de volta que declara à segurança um arquivo desses reprova no selo,
com a frase que diz a quem passar. O que é dela e o brief que só lê o código seguem selando, e nenhum outro papel muda de resposta."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_selo_e_entrega as selo  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from trocar_texto import trocar  # noqa: E402

fc = selo.fc
SEGURANCA = "forge:security-engineer"
CODIGO = ("bin/app", "bin/x.py", "./bin/app", "docs/../bin/app", "bin/", "bin/*", "src/*.ts", "hooks/politica.json", "tests/catraca.py")
WORKFLOW = (".github/workflows/ci.yml", ".github/workflows/", "./.github/workflows/ci.yml")
DELA = ("docs/security/ameacas/x.md", "docs/security/ameacas/", "tests/test_oraculo_x.py", "tests/test_oraculo_*.py")


class SeloDaSeguranca(selo.Repositorio):
    """O `brief selar` de ponta a ponta, com o brief que o `brief gerar` monta."""

    def selar_a_seguranca(self, arquivos, tipo="codigo"):
        def para_a_seguranca(texto):
            texto = trocar(texto, "Agente destino: forge:node-backend", f"Agente destino: {SEGURANCA}")
            return trocar(trocar(texto, "Tipo: codigo", f"Tipo: {tipo}"), "função f em bin/app (E1.1)", "função f contra `bin/app` (E1.1)")
        arq = self.brief(arquivos=arquivos, decisoes=para_a_seguranca)
        arq = arq.rename(arq.with_name("exemplo-security-engineer-1.md"))
        self.gravar("docs/pedidos/exemplo.md", trocar(self.pedido(), "E1.1 (node-backend)", "E1.1 (security-engineer)"))
        return self.selar(arq)

    def test_codigo_declarado_a_seguranca_nao_sela_e_diz_a_quem_passar(self):
        rc, saida = self.selar_a_seguranca("bin/app, .github/workflows/ci.yml, docs/security/ameacas/x.md")
        self.assertEqual(rc, 1, saida)
        self.assertRegex(saida, r'escrita: barrada "bin/app" \(.*passe a quem implementa')
        self.assertRegex(saida, r'escrita: barrada "\.github/workflows/ci\.yml" \(.*workflow é do devops-engineer')
        self.assertIn('escrita: ok "docs/security/ameacas/x.md"', saida)
        self.assertEqual(fc.selos_do_pedido(self.pedido()), [])

    def test_o_que_e_dela_sela_mesmo_citando_o_codigo_que_o_oraculo_testa(self):
        rc, saida = self.selar_a_seguranca("tests/test_oraculo_x.py, docs/security/ameacas/x.md")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(len(fc.selos_do_pedido(self.pedido())), 1)

    def test_brief_de_review_que_le_o_codigo_sela(self):
        rc, saida = self.selar_a_seguranca("bin/app", tipo="review")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(len(fc.selos_do_pedido(self.pedido())), 1)


class EscritaDaSeguranca(unittest.TestCase):
    """A `conferir_escrita` direto, caso a caso."""

    def reprovados(self, caminho, destino=SEGURANCA, tipo="codigo", linha="- arquivos: {}"):
        saida = fc.conferir_escrita({"Entregar": [linha.format(caminho)]}, destino, selo.RAIZ, "melhoria/x", tipo=tipo)
        self.assertTrue(saida)
        return [texto for texto, reprova in saida if reprova]

    def test_codigo_e_workflow_reprovam_no_brief_de_codigo_e_no_de_volta(self):
        for caminho in CODIGO + WORKFLOW:
            for tipo in ("codigo", "volta"):
                with self.subTest(caminho=caminho, tipo=tipo):
                    self.assertIn(fc.PAPEL_SO_PROPOE, "".join(self.reprovados(caminho, tipo=tipo)))

    def test_o_que_e_dela_passa(self):
        for caminho in DELA:
            with self.subTest(caminho):
                self.assertEqual(self.reprovados(caminho), [])

    def test_brief_que_so_le_passa(self):
        for tipo in ("review", "qa", "merge", "desconhecido"):
            with self.subTest(tipo):
                self.assertEqual(self.reprovados("bin/app", tipo=tipo), [])

    def test_sem_a_linha_arquivos_vale_o_caminho_citado(self):  # como o escopo declarado: sem a lista, os citados no Entregar
        self.assertEqual(len(self.reprovados("bin/app", linha="- altere `{}`")), 1)

    def test_nenhum_outro_papel_e_barrado_pela_regra(self):
        papeis = fc.agentes_conhecidos() - {"security-engineer"}
        self.assertGreater(len(papeis), 10)
        for papel in sorted(papeis):
            for caminho in CODIGO + WORKFLOW:
                with self.subTest(papel=papel, caminho=caminho):
                    self.assertNotIn(fc.PAPEL_SO_PROPOE, "".join(self.reprovados(caminho, destino=f"forge:{papel}")))

    def test_a_frase_esta_no_papel_da_seguranca(self):  # se o papel mudar, a regra some em silêncio: este teste acusa
        papel = (selo.RAIZ / "agents" / "security-engineer.md").read_text(encoding="utf-8")
        self.assertIn(f"- {fc.PAPEL_SO_PROPOE}: propõe.", papel.split("## Limites")[1])


if __name__ == "__main__":
    unittest.main()
