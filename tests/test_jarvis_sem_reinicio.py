"""VEL-SEM-REINICIO-COM-PORTOES (v049 E1.1908, triagem E1.1906): com portão de review, QA ou segurança no ar, o Jarvis não
reinicia nem troca a sessão; se for inevitável, avisa o dono antes e espera os pareceres publicados.

Medida: pareceres perdidos por reinício = 0 (caso de 13/12, um reinício com os portões no ar perdeu os pareceres em curso).
Ataques antes do código: (1) a regra não contradiz a retomada por `SendMessage` do mesmo passo, que segue valendo depois de um
reinício inevitável; (2) o teste reprova se o trecho sumir; (3) nenhuma exceção deixa reiniciar sem avisar; (4) R-NEUTRO, sem
nome de projeto (o teste `Neutralidade` da suíte cobre o arquivo inteiro).
"""
import pathlib
import re
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
JARVIS = RAIZ / "agents" / "jarvis.md"
REGRA = ("com eles no ar, não reinicie nem troque a sessão; "
         "se inevitável, avise o dono antes e espere os pareceres publicados.")
RETOMADA = "sem a instância (sessão reiniciada), abra uma nova com o mesmo brief"


def passo5():
    for linha in JARVIS.read_text(encoding="utf-8").splitlines():
        if linha.startswith("5. **Conferência da entrega e code review:**"):
            return linha
    return ""


class SemReinicioComPortoes(unittest.TestCase):
    def test_a_regra_esta_no_passo_5_presa_aos_portoes(self):  # ataque 2
        linha = passo5()
        self.assertTrue(linha, "o passo 5 do Jarvis sumiu")
        self.assertIn("Portões da classe em paralelo, no mesmo head (`R-REVIEW`, `R-SEGURANCA`); " + REGRA, linha)

    def test_nao_contradiz_a_retomada_por_sendmessage(self):  # ataque 1
        linha = passo5()
        self.assertIn("retoma a instância que o deu (`SendMessage` com o id)", linha)
        self.assertIn(RETOMADA, linha)
        # a retomada sem a instância é o caminho depois do reinício inevitável: vem depois da regra, não a substitui
        self.assertLess(linha.index(REGRA), linha.index(RETOMADA))

    def test_nenhuma_excecao_deixa_reiniciar_sem_avisar(self):  # ataque 3
        linha = passo5()
        self.assertEqual(linha.count("inevitável"), 1)
        self.assertIn("se inevitável, avise o dono antes e espere", linha)
        self.assertNotRegex(linha, r"(?i)\b(salvo|exceto|a menos que|sem avisar)\b")

    def test_sem_numero_de_pr_nem_data_no_texto_do_jarvis(self):  # ataque 4: o caso fica no teste, não no agente
        self.assertNotRegex(passo5(), r"#\d+|\d{1,2}/\d{1,2}")


if __name__ == "__main__":
    unittest.main()
