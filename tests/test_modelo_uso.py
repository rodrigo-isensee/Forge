"""Modelo de uso do produto (BP15 P3, E14.1159): campos permitidos e proibidos, evento sem id de requisição nem hora,
retenção padrão sem ADR, regra de leitura do review e a skill apontando para o modelo. O teto de tamanho da skill é um só,
o de tests/fixtures/metricas-texto.json (test_metricas_texto)."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "templates/projeto/docs/devops/uso.md"
PRATICAS = RAIZ / "templates/projeto/docs/engineering/praticas.md"
SKILL = RAIZ / "skills/observabilidade-incidentes/SKILL.md"
PERMITIDOS = ("`evento`", "`funcao`", "`resultado`", "`duracao`", "`versao`", "`dia`")
PROIBIDOS_MINIMOS = (r"\bIP\b", r"\be-mail\b", r"identificador de usuário", r"hash de identificador", r"corpo de requisição",
                     r"identificador de requisição, de rastreio ou de correlação")


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


def secao(texto, titulo):
    """Corpo da seção `## titulo` até a próxima `## `."""
    achou = re.search(r"(?ms)^## %s\n(.*?)(?=^## |\Z)" % re.escape(titulo), texto)
    return achou.group(1) if achou else ""


class ModeloUso(unittest.TestCase):
    def test_permitidos_tem_os_seis_campos(self):
        corpo = secao(ler(MODELO), "Campos permitidos")
        itens = re.findall(r"(?m)^- (`\w+`):", corpo)
        self.assertEqual(tuple(itens), PERMITIDOS)

    def test_proibidos_contem_o_minimo(self):
        corpo = secao(ler(MODELO), "Campos proibidos")
        self.assertGreaterEqual(len(re.findall(r"(?m)^- ", corpo)), 6)
        for padrao in PROIBIDOS_MINIMOS:
            with self.subTest(campo=padrao):
                self.assertRegex(corpo, padrao)

    def test_nenhum_proibido_vira_permitido(self):
        corpo = secao(ler(MODELO), "Campos permitidos")
        for padrao in PROIBIDOS_MINIMOS:
            with self.subTest(campo=padrao):
                self.assertNotRegex(corpo, padrao)

    def test_funcao_e_nome_fixo_nunca_url_nem_rota(self):
        linhas = [l for l in secao(ler(MODELO), "Campos permitidos").splitlines() if l.startswith("- `funcao`")]
        self.assertEqual(len(linhas), 1)
        for termo in ("fixo no código", "nunca URL", "rota com valor", "parâmetro"):
            with self.subTest(termo=termo):
                self.assertIn(termo, linhas[0])

    def test_evento_sai_sem_id_de_requisicao_e_sem_hora(self):
        corpo = secao(ler(MODELO), "Onde fica")
        for termo in ("sem o id da requisição", "sem a hora", "só `dia`", "log próprio"):
            with self.subTest(termo=termo):
                self.assertIn(termo, corpo)

    def test_retencao_tem_padrao_sem_adr(self):
        corpo = secao(ler(MODELO), "Onde fica")
        self.assertIn("sem ADR, o bruto sai na agregação diária ou na rotação do log, o que vier antes", corpo)

    def test_praticas_tem_a_linha_de_leitura_apontando_para_o_modelo(self):
        linhas = [l for l in ler(PRATICAS).splitlines() if "docs/devops/uso.md" in l]
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith("| Evento de uso"))
        self.assertTrue(linhas[0].rstrip().endswith("| leitura |"))

    def test_skill_aponta_para_o_modelo_sem_id_nem_hora(self):
        texto = ler(SKILL)
        uso = secao(texto, "Uso do produto")
        self.assertIn("`evento=uso`", uso)
        self.assertIn("sem id da requisição nem hora", uso)
        self.assertIn("docs/devops/uso.md", uso)


if __name__ == "__main__":
    unittest.main()
