"""MODELOS-PARECER-AVISOS-2: texto cobrado por teste."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def ler(*partes):
    return RAIZ.joinpath(*partes).read_text(encoding="utf-8")


class ModelosDeParecer(unittest.TestCase):
    MODELOS = ("templates/projeto/docs/reviews/_modelo.md", "templates/projeto/docs/qa/_modelo.md",
               "templates/projeto/docs/security/_modelo.md", "docs/security/_modelo.md")

    def test_teto_de_300_diz_que_o_prefixo_nao_conta(self):
        self.assertEqual(len(self.MODELOS), 4)
        for rel in self.MODELOS:
            self.assertIn("o prefixo `A<n> (...) <arquivo>:<linha>` não conta", ler(*rel.split("/")), rel)

    def test_modelo_de_seguranca_do_forge_avisa_da_neutralidade(self):
        self.assertIn("o parecer não cita nome de linguagem", ler("docs", "security", "_modelo.md"))
        self.assertNotIn("neutralidade", ler("templates", "projeto", "docs", "security", "_modelo.md"))


class ReceitaDeEnvioSemFormaDeChave(unittest.TestCase):
    """E1.1649 (SIMPLIFICA-CI, 2º corte): a receita avisa que exemplo com prefixo de chave reprova o passo Segredo do CI."""
    RECEITA = ("skills", "briefs-e-conferencia", "envio-de-parecer.md")
    FRASE = "reprova o passo Segredo do CI"

    def padroes_do_passo_segredo(self):
        """Os padrões de `segredos=( ... )` e de `pessoal=` do script do passo, no dialeto do `re`."""
        fonte = ler("scripts", "verificar-contribuicao.sh")
        bloco = re.search(r"^segredos=\((.*?)^\)", fonte, re.S | re.M).group(1)
        brutos = [m.replace("'\\''", "'") for m in re.findall(r"^\s*'((?:[^']|'\\'')*)'\s*$", bloco, re.M)]
        brutos.append(re.search(r"^pessoal='([^']*)'", fonte, re.M).group(1))
        self.assertGreaterEqual(len(brutos), 7, "o teste perdeu os padrões do script")
        return [re.compile(b.replace("[:space:]", r"\s").replace("[:alnum:]", "A-Za-z0-9")) for b in brutos]

    def test_receita_avisa_do_passo_segredo(self):
        texto = ler(*self.RECEITA)
        self.assertIn(self.FRASE, texto)
        self.assertIn("sem escrevê-la", texto)

    def test_receita_nao_traz_padrao_que_o_passo_reprova(self):
        texto = ler(*self.RECEITA)
        for padrao in self.padroes_do_passo_segredo():
            self.assertIsNone(padrao.search(texto), padrao.pattern)

    def test_padroes_lidos_pegam_a_forma_de_cada_classe(self):
        padroes = self.padroes_do_passo_segredo()
        # Montadas por concatenação: o próprio teste não traz forma que o passo Segredo reprova.
        amostras = ["s" + "k-" + "a" * 20, "gh" + "p_" + "A" * 20, "github" + "_pat_" + "A" * 20,
                    "AK" + "IA" + "B" * 16, "-" * 5 + "BEGIN RSA PRIVATE KEY", "sen" + "ha = abcdef",
                    "/ho" + "me/fulano/"]
        for amostra in amostras:
            self.assertTrue(any(p.search(amostra) for p in padroes), amostra)
        for padrao in padroes:
            self.assertTrue(any(padrao.search(a) for a in amostras), padrao.pattern)


class ModelosLinhaDoCI(unittest.TestCase):
    """E1.2053 (F1 da triagem E1.2036): os modelos de review e de QA ensinam a linha de prova do CI na forma que o
    `forge-check pr` lê (PROVA_DO_CI recusa texto depois de `verde`) e onde vai o comentário."""
    MODELOS = ("templates/projeto/docs/reviews/_modelo.md", "templates/projeto/docs/qa/_modelo.md")
    LINHA = re.compile(r"^- ci: <sha40> verde$", re.M)

    def test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo(self):
        self.assertEqual(len(self.MODELOS), 2)
        for rel in self.MODELOS:
            texto = ler(*rel.split("/"))
            self.assertEqual(len(self.LINHA.findall(texto)), 1, rel)
            self.assertIn("comentário na linha de baixo", texto, rel)

    def test_forma_verde_via_e_comentario_que_nao_ressalva(self):
        """E900.584: a forma do run cancelado é a que o `forge-check pr` lê, e o comentário não ressalva o verde."""
        leitor = re.search(r'^PROVA_DO_CI_VIA = re\.compile\(r"([^"]+)", re\.M\)', ler("bin", "forge-check"), re.M).group(1)
        for rel in self.MODELOS:
            texto = ler(*rel.split("/"))
            formas = re.findall(r"`(- ci: [^`]* via [^`]*)`", texto)
            self.assertEqual(len(formas), 1, rel)
            self.assertRegex(formas[0].replace("<sha40>", "a" * 40), leitor, rel)
            self.assertIn("O comentário não ressalva o verde", texto, rel)


class ModelosLinhaDoAfrouxamento(unittest.TestCase):
    """E900.1838 (D4 do dono de 16/12): os três modelos trazem a linha que a R-CONTRIB pede para o rótulo."""
    MODELOS = ("templates/projeto/docs/reviews/_modelo.md", "templates/projeto/docs/qa/_modelo.md",
               "templates/projeto/docs/security/_modelo.md")
    LINHA = re.compile(r"^afrouxamento real: <sim\|não>\. <motivo>$", re.M)

    def test_linha_uma_vez_e_fora_dos_blocos_lidos_por_maquina(self):
        for rel in self.MODELOS:
            with self.subTest(rel):
                texto = ler(*rel.split("/"))
                achou = list(self.LINHA.finditer(texto))
                self.assertEqual(len(achou), 1)
                secao = re.findall(r"^## .+$", texto[:achou[0].start()], re.M)[-1:]
                self.assertNotIn(secao, (["## Achados"], ["## Sondas"]))


if __name__ == "__main__":
    unittest.main()
