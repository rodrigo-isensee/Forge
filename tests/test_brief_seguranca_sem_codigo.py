"""BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, I-054 (v052 E900.1889): o papel da segurança "Não altera código de produção nem workflow: propõe", e
o hook `conformidade` não barra essa escrita. O brief de código ou de volta que declara à segurança um arquivo desses reprova no selo,
com a frase que diz a quem passar. O que é dela e o brief que só lê o código seguem selando, e nenhum outro papel muda de resposta.
E900.2014: a volta gerada leva o achado de código à lista "De outro papel", e onde o hook já barra vale a mensagem dele."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_brief_volta_do_autor as do_autor  # noqa: E402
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
        saida = fc.conferir_escrita({"Entregar": [linha.format(caminho)], "Tipo": tipo}, destino, selo.RAIZ, "melhoria/x")
        self.assertTrue(saida)
        return [texto for texto, reprova in saida if reprova]

    def test_codigo_e_workflow_reprovam_no_brief_de_codigo_e_no_de_volta(self):
        for caminho in CODIGO + WORKFLOW:
            for tipo in ("codigo", "volta"):
                with self.subTest(caminho=caminho, tipo=tipo):
                    motivos = self.reprovados(caminho, tipo=tipo)
                    self.assertEqual(len(motivos), 1)
                    self.assertIsNotNone(fc.codigo_a_quem_so_propoe(SEGURANCA, caminho, selo.RAIZ, tipo))
                    if not self.reprovados(caminho, tipo="review"):  # o que o hook já barra na raiz do Forge fica com a mensagem dele
                        self.assertIn(fc.PAPEL_SO_PROPOE, motivos[0])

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

    def test_onde_o_hook_ja_barra_a_mensagem_e_a_dele(self):  # A2 do QA: "passe a quem implementa" levaria a outro papel também barrado
        (motivo,) = self.reprovados(".githooks/pre-push")
        self.assertNotIn(fc.PAPEL_SO_PROPOE, motivo)
        self.assertEqual([motivo], self.reprovados(".githooks/pre-push", tipo="review"))  # a resposta só do hook

    def test_nenhum_outro_papel_e_barrado_pela_regra(self):
        papeis = fc.agentes_conhecidos() - {"security-engineer"}
        self.assertGreater(len(papeis), 10)
        for papel in sorted(papeis):
            for caminho in CODIGO + WORKFLOW:
                with self.subTest(papel=papel, caminho=caminho):
                    self.assertIsNone(fc.codigo_a_quem_so_propoe(f"forge:{papel}", caminho, selo.RAIZ, "codigo"))
                    self.assertNotIn(fc.PAPEL_SO_PROPOE, "".join(self.reprovados(caminho, destino=f"forge:{papel}")))

    def test_a_frase_esta_no_papel_da_seguranca(self):  # se o papel mudar, a regra some em silêncio: este teste acusa
        papel = (selo.RAIZ / "agents" / "security-engineer.md").read_text(encoding="utf-8")
        self.assertIn(f"- {fc.PAPEL_SO_PROPOE}: propõe.", papel.split("## Limites")[1])


class VoltaDaSeguranca(do_autor._SemTestesHerdados):
    """E900.2014: o `brief gerar --volta` sem a linha `- arquivos:`, com achado em código e no que a segurança grava."""
    parecer_p = "reprovado"
    volta = do_autor.VoltaSoDoAutor.volta
    PROPOE = {"bin/app:3": "erro perdido", ".github/workflows/ci.yml:7": "passo sem limite"}
    GRAVA = {"docs/security/ameacas/p.md:1": "ameaça sem a condição nova", "tests/test_oraculo_p.py:2": "oráculo sem o caso vazio"}

    def achados(self, gravidade):
        todos = {**self.PROPOE, **self.GRAVA}
        return "".join(f"- A{i} ({gravidade}) {onde} · {texto}\n" for i, (onde, texto) in enumerate(todos.items(), 1))

    def conferir_listas(self, no_trabalho, a_parte):
        for onde, texto in self.PROPOE.items():
            self.assertNotIn(onde, no_trabalho)
            self.assertRegex(a_parte, rf"{texto} \[{onde}\][^\n]*{fc.PAPEL_SO_PROPOE}: passe a quem implementa")
        for onde, texto in self.GRAVA.items():
            self.assertIn(f"{texto} [{onde}]", no_trabalho)
            self.assertNotIn(onde, a_parte)

    def test_achado_de_codigo_vai_a_lista_de_outro_papel_com_o_motivo(self):
        for gravidade in ("bloqueante", "recomendado"):
            with self.subTest(gravidade):
                extra = "" if gravidade == "bloqueante" else "- A9 (bloqueante) docs/security/p.md:3 · falta a data\n"
                saida, no_trabalho, a_parte = self.volta(self.achados(gravidade) + extra, destino=SEGURANCA)
                self.conferir_listas(no_trabalho, a_parte)
                conferencia = self.conferir(self.preenchido(saida), "--destino", SEGURANCA)[1]
                self.assertNotIn("falta achado", conferencia)
                self.assertNotIn("escrita: barrada", conferencia)

    def test_volta_so_com_codigo_nao_deixa_trabalho_a_seguranca(self):
        _, no_trabalho, a_parte = self.volta("- A1 (bloqueante) bin/app:3 · erro perdido\n", destino=SEGURANCA)
        self.assertIn(do_autor.SEM_TRABALHO, no_trabalho)
        self.assertIn("[bin/app:3]", a_parte)

    def test_quem_implementa_recebe_o_achado_de_codigo(self):
        _, no_trabalho, a_parte = self.volta("- A1 (bloqueante) bin/app:3 · erro perdido\n", destino="forge:tech-lead")
        self.assertIn("erro perdido [bin/app:3]", no_trabalho)
        self.assertEqual(a_parte, "")


if __name__ == "__main__":
    unittest.main()
