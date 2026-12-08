"""SED-AVISO-SANDBOX: a seção "Sandbox do Bash" do README explica o aviso do `sed -i`.

No sandbox, `sed -i` edita o arquivo mas imprime "preserving permissions ... Invalid
argument"; o README diz, num item só da seção, que o aviso não é falha e que se usa a
ferramenta Edit (ou Write). Texto puro: lê o README com Path.read_text.
"""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TITULO = "## Sandbox do Bash"
ROTULOS_QUE_FICAM = ("Git", "Validar o plugin", "Conferir")


def secao(texto, titulo=TITULO):
    """Trecho entre o título e o próximo `## `; vazio se o título não existe."""
    linhas = texto.splitlines()
    try:
        inicio = linhas.index(titulo)
    except ValueError:
        return ""
    fim = next((i for i in range(inicio + 1, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    return "\n".join(linhas[inicio + 1:fim])


def itens(trecho):
    """Itens de lista `- **Rótulo:** texto`, um por linha."""
    return [linha for linha in trecho.splitlines() if linha.startswith("- **")]


def rotulo(item):
    achado = re.match(r"- \*\*(.+?):\*\*", item)
    return achado.group(1) if achado else ""


def item_completo(item):
    return "preserving permissions" in item and "`sed -i`" in item and "Edit" in item


def itens_do_aviso(texto):
    """Itens da seção que trazem o aviso, o `sed -i` e a ferramenta Edit juntos."""
    return [item for item in itens(secao(texto)) if item_completo(item)]


class ItemDoAviso(unittest.TestCase):
    def setUp(self):
        self.readme = (RAIZ / "README.md").read_text(encoding="utf-8")

    def test_um_item_da_secao_traz_aviso_sed_e_edit(self):
        # ataque 1: antes da correção nenhuma das três coisas está na seção
        self.assertEqual(len(itens_do_aviso(self.readme)), 1, "um item só, com as três coisas")

    def test_item_diz_que_o_aviso_nao_e_falha_e_que_edita(self):
        item = itens_do_aviso(self.readme)[0]
        self.assertIn("Invalid argument", item)
        self.assertIn("não é falha", item)
        self.assertIn("edita", item)
        self.assertIn("Write", item)

    def test_aviso_aparece_uma_vez_so_na_secao(self):
        # ataque 4: a contagem sobe 1, sem item duplicado
        trecho = secao(self.readme)
        self.assertEqual(sum("preserving permissions" in i for i in itens(trecho)), 1)

    def test_rotulos_vizinhos_continuam(self):
        # ataque 4: os rótulos que já estavam seguem na seção
        rotulos = [rotulo(i) for i in itens(secao(self.readme))]
        for nome in ROTULOS_QUE_FICAM:
            self.assertIn(nome, rotulos)
        self.assertGreaterEqual(len(rotulos), len(ROTULOS_QUE_FICAM) + 1)


class RegraDoCorte(unittest.TestCase):
    """Os ramos de falha do leitor, com textos sintéticos."""

    COMPLETO = ("- **Sed:** `sed -i` imprime preserving permissions ... Invalid argument "
                "mas edita; não é falha; use a ferramenta Edit (ou Write).")

    def test_espalhado_em_dois_itens_reprova(self):
        # ataque 2: aviso num item, Edit em outro
        texto = (f"{TITULO}\n- **A:** `sed -i` imprime preserving permissions.\n"
                 "- **B:** use a ferramenta Edit.\n## Outra\n")
        self.assertEqual(itens_do_aviso(texto), [])

    def test_fora_da_secao_nao_vale(self):
        # ataque 3: a frase em outra seção não conta
        texto = f"## Branches\n{self.COMPLETO}\n{TITULO}\n- **Git:** nada.\n## Outra\n"
        self.assertEqual(itens_do_aviso(texto), [])

    def test_depois_da_proxima_secao_nao_vale(self):
        texto = f"{TITULO}\n- **Git:** nada.\n## Outra\n{self.COMPLETO}\n"
        self.assertEqual(itens_do_aviso(texto), [])

    def test_sem_titulo_nao_vale(self):
        self.assertEqual(itens_do_aviso(self.COMPLETO), [])

    def test_texto_corrido_nao_e_item(self):
        texto = f"{TITULO}\n{self.COMPLETO[len('- **Sed:** '):]}\n"
        self.assertEqual(itens_do_aviso(texto), [])

    def test_completo_na_secao_passa(self):
        texto = f"{TITULO}\n{self.COMPLETO}\n## Outra\n"
        self.assertEqual(len(itens_do_aviso(texto)), 1)


if __name__ == "__main__":
    unittest.main()
