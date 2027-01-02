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
R_LIMITES = RAIZ / "docs" / "regras" / "R-LIMITES.md"


def item(arquivo, inicio):
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        if linha.startswith(inicio):
            return linha
    return ""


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


# ROTULO-PELO-TIME (v048 E14.236, decisão do dono de 29/11, opção A): na develop e na homolog o time aplica e renova o
# `afrouxa-regra` com as três revisões aprovadas no head (forge-check pr); na main o rótulo segue só do dono.
class RotuloNaMainSoDoDono(unittest.TestCase):
    def test_main_segue_do_dono_e_lista_as_regras(self):
        linha = item(R_LIMITES, "- **O rótulo `afrouxa-regra` na `main` é só do dono do Forge.**")
        self.assertTrue(linha, "item do rótulo na main sumiu")
        self.assertIn("com a conta dona do repositório e decisão do dono registrada", linha)
        self.assertIn("aplicar ou delegar esse rótulo a um agente é **proibido**", linha)
        self.assertIn("o PR da `main` lista toda regra afrouxada", linha)
        # a exceção do time vem depois da proibição da main, para não afrouxar a main
        self.assertLess(linha.index("**proibido**"), linha.index("Na `develop` e na `homolog`"))

    def test_texto_antigo_sem_base_saiu(self):
        # o texto antigo proibia o time em qualquer base, contra a decisão do dono de 29/11
        self.assertNotIn("O rótulo `afrouxa-regra` é só do dono do Forge.", R_LIMITES.read_text(encoding="utf-8"))


# Volta 1 do #1000 (v048 E14.281): a exceção do time só vale depois do cartão ROTULO-PELO-TIME-FERRAMENTA (A1 do review,
# A2 da segurança); vale na primeira aplicação e na renovação (A4), com os três pareceres no head (A3).
TIME = "- **Rótulo pelo time na `develop` e na `homolog`"


class RotuloNaDevelopEHomologPeloTime(unittest.TestCase):
    def test_regra_condiciona_a_excecao_ao_cartao_da_ferramenta(self):
        linha = item(R_LIMITES, "- **O rótulo `afrouxa-regra` na `main` é só do dono do Forge.**")
        self.assertIn("Na `develop` e na `homolog`, o time o aplica e renova com as três revisões aprovadas no head, "
                      "só depois do merge do cartão ROTULO-PELO-TIME-FERRAMENTA (`conferencia-da-entrega.md`)", linha)

    def test_sem_a_linha_do_afrouxamento_o_rotulo_nao_e_posto(self):
        linha = item(R_LIMITES, "- **O rótulo `afrouxa-regra` na `main` é só do dono do Forge.**")
        self.assertIn("Sem a linha `afrouxamento real: sim|não` nas três, ou com `sim` sem decisão do dono, não o põe.", linha)

    def test_renovacao_antes_do_cartao_segue_com_o_dono_em_toda_base(self):
        linha = item(CONFERENCIA, "- **Renovação do rótulo:**")
        self.assertIn("**Na `main`**, e na `develop` e na `homolog` até o merge do cartão ROTULO-PELO-TIME-FERRAMENTA, "
                      "o Jarvis só o aplica de novo com decisão do dono registrada", linha)
        self.assertNotIn("forge-check pr", linha)

    def test_item_do_time_so_vale_depois_do_cartao(self):
        linha = item(CONFERENCIA, TIME)
        self.assertTrue(linha, "item do rótulo pelo time sumiu")
        self.assertIn("só vale depois do merge do cartão ROTULO-PELO-TIME-FERRAMENTA na `develop`", linha)
        self.assertIn("a catraca do PR da `main` não herda o rótulo do time", linha)
        self.assertIn("R3 da Emenda ROTULO-PELO-TIME do ADR 0018", linha)
        self.assertIn("Até esse merge, o rótulo segue com o dono, item a item.", linha)
        # a condição vem antes da regra do time: lida até a metade, a exceção não vale já
        self.assertLess(linha.index("só vale depois do merge"), linha.index("o time só aplica o rótulo"))

    def test_item_do_time_cobre_aplicacao_e_renovacao_com_os_tres_pareceres(self):
        linha = item(CONFERENCIA, TIME)
        self.assertIn("na primeira aplicação e em cada renovação, o time só aplica o rótulo com review, QA e segurança "
                      "aprovados no head atual", linha)
        self.assertIn("(`review`, `qa` e `revisao-seguranca`, os `EXIGIDOS` de `bin/forge_autorizacao.py`)", linha)
        self.assertIn("com `commit:` igual ao head, mesmo quando a classe do PR não pede segurança", linha)
        self.assertIn("`forge-check pr <pedido>` aprovado nesse head, com a saída registrada no Histórico do pedido antes de aplicar",
                      linha)
        self.assertIn("sem isso, não aplica nem renova", linha)
        self.assertIn("Na `main`, nunca: lá o rótulo é só do dono", linha)

    def test_os_tres_tipos_citados_sao_os_exigidos_da_ferramenta(self):
        # o texto não pode citar um tipo que a ferramenta não exige (ou omitir um que exige)
        import re
        fonte = (RAIZ / "bin" / "forge_autorizacao.py").read_text(encoding="utf-8")
        exigidos = re.search(r'^EXIGIDOS = \(([^)]*)\)', fonte, re.M).group(1)
        self.assertEqual(re.findall(r'"([^"]+)"', exigidos), ["review", "qa", "revisao-seguranca"])

    def test_adr_alinha_a_emenda_a_decisao_de_29_11(self):
        texto = (RAIZ / "docs" / "adr" / "0018-autorizacao-do-dono-gravada.md").read_text(encoding="utf-8")
        inicio = texto.index("## Emenda ROTULO-PELO-TIME")
        trecho = texto[inicio:texto.index("\n## ", inicio + 1)]
        self.assertIn("### Atualização de 29/11 (decisão do dono, opção A)", trecho)
        self.assertIn("O efeito de R1 passa a esperar o merge do cartão ROTULO-PELO-TIME-FERRAMENTA", trecho)


if __name__ == "__main__":
    unittest.main()
