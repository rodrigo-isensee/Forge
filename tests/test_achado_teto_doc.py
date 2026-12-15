"""ACHADO-TETO-DOC: o teto de 300 do achado. 0.44.2: o agente cita a regra do parecer; o teto é provado no forge-check
(tests/test_textos_034.py, ModelosDeParecer)."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_regra_id import ids, ler  # noqa: E402


class AchadoTetoDoc(unittest.TestCase):
    def test_security_engineer_cita_a_regra_do_parecer(self):
        self.assertLessEqual({"R-REVIEW", "R-SEGURANCA"}, ids(ler("agents/security-engineer.md")))


class ParecerCurto(unittest.TestCase):
    """v047 E2.276 (TEMPO-A, A10): mitigação pelo ID, gatilhos em uma linha e volta sem recopiar a rodada anterior."""

    ARQUIVOS = ("agents/security-engineer.md", "docs/security/_modelo.md", "templates/projeto/docs/security/_modelo.md")
    FRASES = ("citada pelo ID dela (ex.: `M1.1`)", "sem recopiar o texto", "não recopie a rodada anterior (ela fica no git)",
              "`Gatilhos: ")

    def test_agente_e_modelos_trazem_as_tres_regras_do_parecer_curto(self):
        for caminho in self.ARQUIVOS:
            texto = ler(caminho)
            for frase in self.FRASES:
                with self.subTest(arquivo=caminho, frase=frase):
                    self.assertIn(frase, texto)

    def test_os_dois_modelos_seguem_iguais(self):
        self.assertEqual(ler("docs/security/_modelo.md"), ler("templates/projeto/docs/security/_modelo.md"))

    def test_gatilhos_do_modelo_em_uma_linha(self):
        for caminho in self.ARQUIVOS[1:]:
            secao = ler(caminho).split("## Gatilhos\n", 1)[1].split("\n\n", 1)[0]
            with self.subTest(arquivo=caminho):
                self.assertEqual(secao.count("\n"), 0)
                self.assertIn("`Gatilhos: ", secao)


# META85 (v0478 E35.1): texto que decide a volta → frase que prova a regra nele.
CARTAO = {
    "docs/regras/R-REVIEW.md": "a de review e QA vira cartão depois do merge; a de segurança é corrigida antes",
    "docs/regras/R-SEGURANCA.md": "O resto é recomendação, que volta e é corrigida antes do merge",
    "agents/tech-lead.md": "o `recomendado` segue a regra e promovê-lo",
    "agents/qa-engineer.md": "o `recomendado` segue a regra e promovê-lo",
    "agents/security-engineer.md": "o seu `recomendado` volta e é corrigido antes do merge",
    "skills/briefs-e-conferencia/SKILL.md": "o recomendado da segurança e o CI vermelho viram **um** brief de volta",
    "skills/briefs-e-conferencia/autor-ate-o-merge.md": "a de review e a de QA seguem `R-REVIEW` (META85)",
    "skills/trabalho-em-paralelo/SKILL.md": "o `recomendado` segue `R-REVIEW`)",
    "templates/projeto/docs/reviews/_modelo.md": "não devolve e vira cartão depois do merge",
    "templates/projeto/docs/qa/_modelo.md": "não devolve e vira cartão depois do merge",
    "templates/projeto/docs/security/_modelo.md": "na segurança, volta ao autor e é corrigido antes do merge",
    "templates/projeto/docs/devops/_modelo.md": "não devolve e vira cartão depois do merge",
    "agents/devops-engineer.md": "o `recomendado` segue a regra e promovê-lo pede",
    "docs/security/_modelo.md": "na segurança, volta ao autor e é corrigido antes do merge",
}


class RecomendadoViraCartao(unittest.TestCase):
    """META85-RECOMENDADO-VIRA-CARTAO (v0478 E35.1, ordem do dono de 18/11 17:00): o achado `recomendado` de review e de QA
    não gera volta, vira cartão depois do merge; o `recomendado` da segurança continua corrigido antes, na volta. A regra mora
    em `docs/regras/R-REVIEW.md` e chega aos textos que decidem a volta: o Jarvis, os três portões, a skill do brief de volta e
    os modelos de parecer. Neutro: vale para todos os projetos (os modelos vão para cada um pelo `forge-init`)."""

    def test_cada_texto_que_decide_a_volta_traz_a_regra(self):
        self.assertGreaterEqual(len(CARTAO), 14)
        for rel, frase in CARTAO.items():
            with self.subTest(arquivo=rel):
                self.assertIn(frase, ler(rel))

    def test_o_passo_6_do_jarvis_separa_review_e_qa_da_seguranca(self):
        passo6 = next(l for l in ler("agents/jarvis.md").splitlines() if l.startswith("6. **QA**"))
        self.assertIn("o recomendado segue `R-REVIEW` e `R-SEGURANCA`", passo6)
        self.assertNotIn("recomendado de review e QA vira cartão", passo6)  # DECISÃO DO DONO 2026-12-14 23:38: a regra fica só em R-REVIEW

    def test_o_brief_de_volta_inclui_so_o_recomendado_da_seguranca(self):
        volta = ler("skills/briefs-e-conferencia/autor-ate-o-merge.md")
        self.assertIn("Recomendação não entra, salvo a de segurança, que entra por `--incluir <parecer>:A<n>`", volta)
        self.assertNotIn("a de review e a de QA viram cartão", volta)  # DECISÃO DO DONO 2026-12-14 23:38: a regra fica só em R-REVIEW

    def test_nenhum_texto_manda_corrigir_antes_o_recomendado_de_review_ou_qa(self):
        """A regra antiga ('achado `recomendado` incluso' na correção antes dos portões) gerava a volta que a META85 corta."""
        antigos = ("achado `recomendado` incluso", "o resto é `recomendado` e não devolve.", "O resto é recomendação e não devolve")
        arquivos = [*CARTAO, "agents/jarvis.md"]
        self.assertGreaterEqual(len(arquivos), 13)
        for rel in arquivos:
            for antigo in antigos:
                with self.subTest(arquivo=rel, antigo=antigo):
                    self.assertNotIn(antigo, ler(rel))
        for rel in ("agents/tech-lead.md", "agents/qa-engineer.md"):
            with self.subTest(arquivo=rel):
                self.assertIsNone(re.search(r"`recomendado`[^.;]*corrigid", ler(rel)))


# SEGURANCA-RECOMENDADO-ALINHAR-FONTES (v048 E14.440; decisão do dono de 2026-11-28 11:47, C): o passo 6 do Jarvis
# diz que o recomendado de segurança não explorável pelo revisor, sem outra volta, vira cartão. A regra e os dois textos
# que decidem a volta dizem o mesmo, cada um com as próprias palavras, e o explorável continua voltando.
NAO_EXPLORAVEL = {
    "docs/regras/R-SEGURANCA.md": "A que o revisor abre com `não explorável:`, sem outra volta, vira cartão",
    "skills/briefs-e-conferencia/autor-ate-o-merge.md": "sozinha, não abre volta: vira cartão (`R-SEGURANCA`)",
    "agents/security-engineer.md": "salvo o aberto por `não explorável:` (`R-SEGURANCA`; na dúvida, não marque)",
}


class RecomendadoNaoExploravel(unittest.TestCase):
    def test_as_tres_fontes_trazem_o_passo_6(self):
        for rel, frase in NAO_EXPLORAVEL.items():
            with self.subTest(arquivo=rel):
                self.assertIn(frase, ler(rel))

    def test_so_o_revisor_marca_e_o_exploravel_segue_voltando(self):
        regra = ler("docs/regras/R-SEGURANCA.md")
        self.assertIn("O resto é recomendação, que volta e é corrigida antes do merge (G1.2", regra)
        self.assertIn("o bloqueante pede `explorável: S<n>`", regra)

    def test_a_volta_aberta_vale_por_qualquer_motivo(self):  # review A3: a decisão C não estreita o motivo da volta aberta
        texto = ler("skills/briefs-e-conferencia/autor-ate-o-merge.md")
        self.assertIn("só entra numa volta já aberta por qualquer motivo", texto)
        self.assertNotIn("já sai por outro portão", texto)

    def test_os_textos_nao_copiam_a_frase_um_do_outro(self):
        frases = list(NAO_EXPLORAVEL.values())
        for rel in NAO_EXPLORAVEL:
            texto = ler(rel)
            for frase in frases:
                if frase != NAO_EXPLORAVEL[rel]:
                    with self.subTest(arquivo=rel, frase=frase):
                        self.assertNotIn(frase, texto)


# APROVADO-SEGUE-RECOMENDADO-SEPARADO (v048 E14.833, ordem do dono de 30/11 19:46): o item com os pareceres aprovados segue
# sozinho para a junção, sem esperar o dono, e o `recomendado` de review e de QA vira cartão na lista de ideias, fora do pedido
# do dono. A regra mora em `docs/regras/R-REVIEW.md` (também invariante em tests/config.json) e chega aos textos que decidem a
# junção e o destino do recomendado: o Jarvis, o tech-lead, o QA e a skill do trabalho em paralelo.
IDEIAS = "o `recomendado` vira cartão depois do merge, nas ideias"  # texto antigo: a DECISÃO DO DONO de 2026-12-14 23:38 o tira dos agentes


SEGUE_A_REGRA = "o `recomendado` segue a regra e promovê-lo exige `critério mudou:` com o motivo (`R-REVIEW`)"


def linha(rel, comeco):
    return next(l for l in ler(rel).splitlines() if l.lstrip().startswith(comeco))


class AprovadoSegueRecomendadoSeparado(unittest.TestCase):
    def test_a_regra_traz_o_aprovado_sozinho_e_o_recomendado_nas_ideias(self):
        regra = ler("docs/regras/R-REVIEW.md")
        self.assertIn("(`R-QA`); aprovado segue sozinho para a junção.", linha("docs/regras/R-REVIEW.md", "- **Uma passada:**"))
        self.assertIn("a de segurança é corrigida antes. O cartão vai às ideias, fora do pedido do dono.", regra)

    def test_o_tech_lead_e_o_qa_mandam_o_recomendado_a_regra(self):
        """DECISAO-DE-NEGOCIO-SO-COM-DONO (v049 E1.2269): o destino do recomendado mora só em R-REVIEW; os agentes a citam."""
        for rel in ("agents/tech-lead.md", "agents/qa-engineer.md"):
            with self.subTest(arquivo=rel):
                achados = linha(rel, "**Achados:**")
                self.assertIn(SEGUE_A_REGRA, achados)
                self.assertNotIn(IDEIAS, achados)

    def test_quem_integra_deixa_o_aprovado_seguir_sozinho(self):
        casos = {("agents/jarvis.md", "8. **Integração:**"): "o item segue sozinho: o `tech-lead` o integra na `develop`",
                 ("agents/tech-lead.md", "5. **Integrar"): "o item segue sozinho para a `develop`",
                 ("skills/trabalho-em-paralelo/SKILL.md", "- **Integração contínua (D2):**"): "a entrega conferida e segue sozinho;"}
        self.assertEqual(len(casos), 3)
        for (rel, comeco), frase in casos.items():
            with self.subTest(arquivo=rel):
                self.assertIn(frase, linha(rel, comeco))


if __name__ == "__main__":
    unittest.main()
