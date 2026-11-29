"""JARVIS-DESCRICAO-E-ROTULO (v048 E14.137, A1 da segurança em a88cf38): o Jarvis só renova o `afrouxa-regra` com decisão do
dono que cite o head novo do PR; sem ela, não renova e pergunta.

Sonda S1 do parecer de segurança (o motivo de o texto ser a barreira, e não o hook):
gh api user --jq .login (conta do gh da sessão) contra a chave dono de tests/config.json
espera: contas diferentes, para o exigir_dono do hook barrar o Jarvis; obtido: iguais na estação do Forge, o hook deixa passar.
"""
import pathlib
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CONFERENCIA = RAIZ / "skills" / "briefs-e-conferencia" / "conferencia-da-entrega.md"


def linha_da_renovacao():
    for linha in CONFERENCIA.read_text(encoding="utf-8").splitlines():
        if linha.startswith("- **Renovação do rótulo:**"):
            return linha
    return ""


class RenovacaoDoRotuloPeloDono(unittest.TestCase):
    def test_exige_decisao_que_cite_o_head(self):
        linha = linha_da_renovacao()
        self.assertTrue(linha, "linha da renovação do rótulo sumiu")
        self.assertIn("decisão do dono registrada que cite o head novo do PR (sha)", linha)
        self.assertIn("sem ela, não renova e pergunta ao dono", linha)

    def test_hook_nao_aparece_como_barreira(self):
        # na conta do dono (S1) o hook não distingue o Jarvis: o texto não pode vendê-lo como a conferência que basta
        linha = linha_da_renovacao()
        self.assertNotIn("o hook `conformidade` confere a conta", linha)
        self.assertIn("a barreira é a decisão que cita o head, não o hook", linha)

    def test_skill_aponta_a_condicao(self):
        # o núcleo do Jarvis não cabe a condição (teto de frase e de caracteres, diretriz 25): a skill que ele lê aponta o detalhe
        texto = (RAIZ / "skills" / "briefs-e-conferencia" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("PR e rótulo: `conferencia-da-entrega.md` nesta skill", texto)


if __name__ == "__main__":
    unittest.main()
