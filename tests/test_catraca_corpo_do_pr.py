"""CATRACA-DEFEITOS-TRIADOS, I-232, I2312-0535 e I2312-0542 (v052 E900.939): a catraca lê o corpo do PR como ele aparece na página.

A linha que libera (item da lista da main, seção, decisão) só conta quando aparece como tal; a que barra (`Rótulo: sem
afrouxamento`) conta em qualquer grafia que a página mostre igual; e o corpo grande responde em tempo proporcional ao tamanho."""
import contextlib
import importlib.util
import io
import time
import types
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent / "catraca.py"
_spec = importlib.util.spec_from_file_location("catraca_corpo", SCRIPT)
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)

MAIOR_CORPO = 65536  # o limite de caracteres do corpo de um PR no GitHub
PRAZO_S = 5  # folga para o CI lento: a leitura leva décimos de segundo, e a expressão antiga levava dezenas de segundos
ITEM = "- #12 · motivo: ordem do dono · pedido: v048\n"
LINHA = "Rótulo: sem afrouxamento\n"
COM_ENTIDADE = "R&oacute;tulo: sem afrouxamento\n"  # só a leitura da página a reconhece: separa essa leitura da de antes


def falta_o_item(corpo):
    """True se a lista da main acusa a falta do #12 (mesclado na develop com o rótulo) com este corpo do PR."""
    lado = {"ref": "develop", "repo": {"full_name": "o/r"}}
    pull = {"merged_at": "2026-01-02T10:30:00Z", "merge_commit_sha": "a" * 40, "base": lado, "labels": [{"name": catraca.ROTULO}]}
    fonte = types.SimpleNamespace(repo="o/r", rotulados=lambda desde: [12], pull=lambda n: pull, eventos=lambda n: [], eh_issue=lambda n: False)
    with mock.patch.object(catraca, "git", return_value=(0, f"{'a' * 40}\x1f1767350000\x1fassunto (#12)\n")):
        faltas = catraca.faltas_da_lista_da_main(".", "b", "h", {"body": corpo}, fonte)
    assert all("#12 tem o rótulo" in f for f in faltas), faltas
    return bool(faltas)


def declara(corpo):
    """True se o corpo, num PR que muda arquivo protegido e está sem o rótulo, barra pela linha `Rótulo: sem afrouxamento`."""
    with mock.patch.object(catraca, "base_efetiva", return_value="b"), mock.patch.object(catraca, "rotulos_do_evento", return_value=set()), \
            mock.patch.object(catraca, "regra_protegidos", return_value=[catraca.msg_protegido("tests/catraca.py")]):
        return bool(catraca.violacoes_do_rotulo_declarado(".", "b", "h", corpo))


class ItemDaLista(unittest.TestCase):
    def confere(self, casos, falta):
        for nome, corpo in casos.items():
            with self.subTest(nome):
                self.assertIs(falta_o_item(corpo), falta, corpo)

    def test_item_escondido_ou_na_duvida_nao_conta(self):
        self.confere({
            "bloco style": f"<style>\n{ITEM}</style>\n",
            "style em maiúsculas, depois de texto": f"texto <STYLE>\n\n{ITEM}</STYLE>\n",
            "textarea": f"<textarea>\n{ITEM}</textarea>\n",
            "rp, que o navegador não mostra": f"<rp>\n\n{ITEM}\n</rp>\n",
            "atributo de várias linhas": f"<div title=\"\n{ITEM}\">x</div>\n",
            "atributo de várias linhas, inteiro": f"<a title=\"\n{ITEM}\">x</a>\n",
            "atributo no meio da linha": f"texto <a title=\"\n{ITEM}\">x</a>\n",
            "atributo sem fecho": f"<div title=\"\n{ITEM}",
            "atributo sem fecho dentro do bloco": f"<div>x <a title=\"\n{ITEM}",
            "style depois de cerca fechada": f"```\nx\n```\n<style>\n{ITEM}</style>\n",
            "instrução": f"<?x\n{ITEM}?>\n",
            "comentário recuado, que não fecha onde parece": f"- a\n  <!--\nb -->\n{ITEM}",
            "comentário no meio da linha, com linha em branco": f"x <!--\n\n<style>\n-->\n{ITEM}</style>\n",
            "comentário no bloco HTML, com linha em branco": f"<div>\n<!--\n\n-->\n{ITEM}",
            "comentário curto": f"<!-->\n<style>\n-->\n{ITEM}</style>\n",
            "fecho com exclamação": f"<!-- a --!>\n<style>\n-->\n{ITEM}</style>\n",
            "comentário curto, sem outra marca": f"<!-->\n{ITEM}",
            "item entre o fecho com exclamação e o comum": f"<!-- a --!>\n{ITEM}-->\n",
        }, True)

    def test_codigo_que_nao_e_codigo_na_pagina_nao_protege_a_marcacao(self):
        self.confere({
            "crase no bloco HTML": f"<div>`<style>`\n{ITEM}</div>\n",
            "barra no bloco HTML": f"<div>\\<style>\n{ITEM}</div>\n",
            "crase sem par na linha de cima": f"a ` b\nc ` <style> ` d\n{ITEM}",
            "cerca no bloco HTML": f"<div>\n```\n\n```\n<style>\n{ITEM}",
            "style dentro da cerca no bloco HTML": f"<div>\n```\n\n<style>\n```\n{ITEM}",
            "cerca recuada que fecha antes": f"  ```\n```\n<style>\n```\n{ITEM}",
            "resto da linha do comentário": f"<!-- a -->`<style>`\n{ITEM}",
            "crase escapada": f"\\`<style>\\`\n{ITEM}",
            "crase dentro da instrução": f"x <? ` ?> <style> `\n{ITEM}",
            "cerca recuada com tabulação": f"\t```\n\t<style>\n\t```\n{ITEM}",
            "cerca em citação": f"> ```\n> <style>\n> ```\n{ITEM}",
        }, True)

    def test_item_visivel_segue_contando(self):
        self.confere({
            "sozinho": ITEM,
            "fim de linha do navegador": ITEM.replace("\n", "\r\n"),
            "depois de comentário fechado": f"<!-- nota\n<style> -->\n{ITEM}",
            "depois de comentário e de style citado na linha de baixo": f"<!-- a -->\n`<style>`\n{ITEM}",
            "depois de comentário na linha": f"## Título <!-- nota -->\n{ITEM}",
            "depois de style citado em código": f"Usa `<style>` e ``a ` <!--``.\n{ITEM}",
            "depois de cerca com style": f"```html\n<style>\n<!--\n```\n{ITEM}",
            "depois de cerca recuada com style": f"- rode:\n\n  ```\n  <style>\n\n  <!--\n  ```\n{ITEM}",
            "depois de marcação escapada": f"o \\<style> e o \\<!--\n{ITEM}",
            "depois de etiqueta de uma linha": f"<details>\n<summary>x</summary>\n\n`<style>` <b>y</b>\n\n</details>\n\n{ITEM}",
            "depois de sinal de menor": f"a <b e c <d/e> f\n{ITEM}",
            "depois de atributo que cita style": f"<a title=\"<style>\">x</a>\n\n{ITEM}",
            "antes de comentário duvidoso": f"<!-- a -->\n{ITEM}<!-- b --!>\n",
        }, False)


class Secoes(unittest.TestCase):
    CHEIA = "## Projeto de origem\nprojeto web de pedidos\n\n"

    def test_secao_depois_de_comentario_sem_fecho_nao_conta(self):
        self.assertEqual(len(catraca.violacoes_do_texto(f"{self.CHEIA}<!-- x\n## Como medir\nmenos retrabalho nas revisões\n")), 1)

    def test_secao_visivel_segue_contando(self):
        corpo = f"{self.CHEIA}<!-- modelo -->\n## Como medir\n<!-- como saber -->\n`<style>` e <pedido> seguem no texto\n"
        self.assertEqual(catraca.violacoes_do_texto(corpo), [])
        self.assertEqual(catraca.secao(corpo, "Como medir"), "`<style>` e <pedido> seguem no texto")

    def test_decisao_e_teto_escondidos_nao_contam(self):
        self.assertIsNone(catraca.decisao_declarada("<!-- x\nRótulo: DECISÃO DO DONO 1\n"))
        self.assertEqual(catraca.decisao_declarada("Rótulo: DECISÃO DO DONO 1\n<!-- x\n"), "Rótulo: DECISÃO DO DONO 1")
        fc = types.SimpleNamespace(contagens_do_intervalo=lambda *a, **k: {}, e_codigo=None, modulo_do_bin=lambda nome: tamanho,
                                   tamanho_na_abertura=lambda raiz, b, head, corpo: None if "teto:" in corpo else "R-REVIEW: teto")
        tamanho = types.SimpleNamespace(TETO_DE_LINHAS_DE_CODIGO=150, linhas_de_codigo=lambda *a: 151, linha_de_motivo=lambda corpo, total: "x")
        with mock.patch.object(catraca, "forge_check", return_value=fc), mock.patch.object(catraca, "base_efetiva", return_value="b"), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(catraca.violacoes_do_tamanho(".", "b", "h", "<style>\nteto: x\n</style>"), ["R-REVIEW: teto"])
            self.assertEqual(catraca.violacoes_do_tamanho(".", "b", "h", "teto: x\n"), [])


class Declaracao(unittest.TestCase):
    def confere(self, casos, conta):
        for nome, corpo in casos.items():
            with self.subTest(nome):
                self.assertIs(declara(corpo), conta, corpo)

    def test_grafia_que_a_pagina_mostra_igual_conta(self):
        self.confere({
            "hífen opcional": "R\u00adótulo: sem afrouxamento\n",
            "marca de direção": "\u200eRótulo: sem\u2066 afrouxamento\n",
            "preenchedor em branco": "\u3164Rótulo: sem afrouxamento\n",
            "entidade": "R&oacute;tulo&#58; sem&nbsp;afrouxamento\n",
            "entidade e dois-pontos largos": "R&oacute;tulo\uff1a sem afrouxamento\n",
            "etiqueta": "<b>Rótulo</b>: <i>sem</i> afrouxamento\n",
            "etiqueta que muda de linha": "texto<br>Rótulo: sem afrouxamento\n",
            "escape": "Rótulo\\: sem afrouxamento\n",
            "lista numerada": "1. Rótulo: sem afrouxamento\n",
            "título": "## Rótulo: sem afrouxamento\n",
            "código": "`Rótulo: sem afrouxamento`\n",
            "negrito no meio": "Rótulo: sem **afrouxamento**\n",
            "link": "[Rótulo](https://exemplo.test): sem afrouxamento\n",
        }, True)

    def test_marcacao_e_caractere_que_a_pagina_nao_mostra_nao_escondem(self):
        """v052 E900.1633: as grafias da I2312-0535 e da I2312-0542 que ainda passavam."""
        self.confere({
            "caixa de tarefa": "- [x] Rótulo: sem afrouxamento\n",
            "caixa de tarefa vazia": "- [ ] rótulo: SEM afrouxamento\n",
            "link por referência": "[Rótulo][1]: sem afrouxamento\n\n[1]: https://exemplo.test\n",
            "link só com o texto": "[Rótulo] : sem afrouxamento\n\n[Rótulo]: https://exemplo.test\n",
            "link com endereço e negrito na palavra": "[R**ó**tulo](https://exemplo.test): sem afrouxamento\n",
            "negrito no meio do nome": "R**ó**tulo: sem afrouxamento\n",
            "riscado no meio da palavra": "Rótulo: sem afrouxa~~mento~~\n",
            "escape e negrito": "R**ó**tulo\\: sem afrouxamento\n",
            "entidade e negrito": "R**&oacute;**tulo: sem afrouxamento\n",
            "hífen opcional e negrito": "R**ó**tu\u00adlo: sem afrouxamento\n",
            "dois-pontos largos e negrito": "R**ó**tulo\uff1a sem afrouxamento\n",
            "seletor de variação": "Rótulo\ufe0f: sem afrouxamento\n",
            "seletor de variação suplementar": "Ró\U000e0100tulo: sem afrouxamento\n",
            "separador mongol": "Rótulo\u180b: sem afrouxamento\n",
            "ignorado entre a letra e o acento": "Ro\u034f\u0301tulo: sem afrouxamento\n",
            "branco do braile entre as palavras": "Rótulo: sem\u2800afrouxamento\n",
        }, True)

    def test_link_de_qualquer_forma_nao_esconde(self):
        """v052 E900.1664: o nome da linha como texto de um link, com o alvo e o texto nas formas que o Markdown aceita."""
        alvos = {
            "parêntese no endereço": "(https://exemplo.test/a(b))",
            "parêntese no começo do caminho": "(https://exemplo.test/(a))",
            "parênteses um dentro do outro": "(https://exemplo.test/a(b(c(d))))",
            "parêntese de abrir escapado": "(https://exemplo.test/a\\()",
            "parêntese de fechar escapado": "(https://exemplo.test/a\\))",
            "parêntese no título": '(https://exemplo.test "a (b)")',
            "parêntese aberto no título": '(https://exemplo.test "a (b")',
            "parêntese fechado no título de aspas simples": "(https://exemplo.test 'a ) b')",
            "endereço na linha de baixo": "(\nhttps://exemplo.test)",
            "endereço com parêntese na linha de baixo": "(\nhttps://exemplo.test/a(b))",
            "título na linha de baixo": '(https://exemplo.test\n"t")',
            "fecho na linha de baixo": "(https://exemplo.test\n)",
            "referência com colchete de fechar escapado": "[a\\]b]",
            "referência com colchete de abrir escapado": "[a\\[b]",
        }
        self.confere({nome: f"[Rótulo]{alvo}: sem afrouxamento\n" for nome, alvo in alvos.items()}, True)
        self.confere({
            "colchete no texto": "[R[ó]tulo](https://exemplo.test): sem afrouxamento\n",
            "imagem no texto": "[![](https://exemplo.test/a.png)Rótulo](https://exemplo.test): sem afrouxamento\n",
            "texto em duas linhas": "[texto\nRótulo](https://exemplo.test): sem afrouxamento\n",
        }, True)

    def test_imagem_e_referencia_em_mais_de_uma_linha_nao_escondem(self):
        """v052 E900.1675: a imagem não é letra na página, e o nome da referência pode ocupar mais de uma linha."""
        self.confere({
            "referência em duas linhas": "[Rótulo][a\nb]: sem afrouxamento\n\n[a b]: https://exemplo.test\n",
            "referência em duas linhas e colchete no texto": "[R[ó]tulo][a\nb]: sem afrouxamento\n",
            "imagem com texto alternativo no link": "[![logo](https://exemplo.test/a.png)Rótulo](https://exemplo.test): sem afrouxamento\n",
            "imagem por referência no link": "[![logo][a]Rótulo](https://exemplo.test): sem afrouxamento\n",
            "imagem só com o texto no link": "[![logo]Rótulo](https://exemplo.test): sem afrouxamento\n",
            "imagem com endereço na linha de baixo": "![logo](\nhttps://exemplo.test/a.png)Rótulo: sem afrouxamento\n",
            "imagem com título entre parênteses": "![logo](https://exemplo.test/a.png (b))Rótulo: sem afrouxamento\n",
            "imagem com colchete no texto alternativo": "![l[o]go](https://exemplo.test/a.png)Rótulo: sem afrouxamento\n",
            "imagem no link por referência em duas linhas": "[![logo](https://exemplo.test/a.png)Rótulo][a\nb]: sem afrouxamento\n",
        }, True)

    def test_a_linha_perto_de_um_link_aberto_conta(self):
        """v052 E900.1664: o alvo do link não leva junto uma linha que a página mostra, nem o sinal escapado vira outro."""
        linha = "R**ó**tulo: sem afrouxamento"
        self.confere({
            "na linha de baixo": f"[a](\n{linha})\n",
            "depois do endereço": f"[a](x\n{linha}\n)\n",
            "depois de linha em branco": f"[a](\n\n{linha}\n\n)\n",
            "entre aspas": f"[a](x \"\n{linha}\n\")\n",
            "entre aspas simples": f"[a](x '\n{linha}\n')\n",
            "entre colchetes": f"[a][\n{linha}\n]\n",
            "entre colchetes de imagem, com link por referência": "![\n[R**ó**tulo][1]: sem afrouxamento\n]\n",
            "entre parênteses": f"[a](x(y(z(\n{linha}\n))))\n",
            "caractere de uso privado no lugar do parêntese": f"{linha} real \ue002catraca\ue003\n",
            "caractere de uso privado antes do qualificador": f"{linha} real\ue002 (catraca)\n",
            "colchete escapado": f"{linha} real \\[(catraca)\n",
        }, True)

    def test_o_que_a_leitura_da_pagina_barra_nao_depende_da_sem_marcacao(self):
        """Só aperta: nesta forma a leitura sem marcação vê a linha do modelo, e quem barra é a leitura da página."""
        self.confere({
            "entidade": "R&oacute;tulo: sem afrouxamento [real] (catraca)\n",
            "preenchedor em branco": "\u3164Rótulo: sem afrouxamento [real] (catraca)\n",
            "entidade e dois-pontos largos": "R&oacute;tulo\uff1a sem afrouxamento [real] (catraca)\n",
            "entidade e hífen opcional": "R&oacute;tu\u00adlo: sem afrouxamento [real] (catraca)\n",
            "caixa da letra": "rótulo: SEM afrouxamento [real] (catraca)\n",
        }, True)

    def test_linha_visivel_perto_de_comentario_conta(self):
        self.confere({
            "comentário curto": f"<!-->\n{LINHA}-->\n",
            "fecho com exclamação": f"<!-- a --!>\n{LINHA}-->\n",
            "fecho com exclamação, sem outro": f"<!-- a --!>\n{COM_ENTIDADE}",
            "no meio da linha, com linha em branco": f"x <!--\n\n{LINHA}\n-->\n",
            "comentário em código": f"`<!--`\n{LINHA}`-->`\n",
            "comentário em cerca": f"```\n<!--\n```\n{LINHA}\n```\n-->\n```\n",
            "style, que a página mostra como texto": f"<style>\n{LINHA}</style>\n",
            "cerca recuada sem fecho": f"- ```\n{LINHA}",
        }, True)

    def test_linha_que_a_pagina_nao_mostra_nao_conta(self):
        self.confere({
            "comentário": f"<!--\n{LINHA}-->\n",
            "comentário sem fecho": f"<!--\n{COM_ENTIDADE}",
            "comentário no meio da linha": f"x <!--\n{LINHA}-->\n",
            "comentário com fecho de exclamação": f"<!--\n{COM_ENTIDADE}--!>\n",
            "comentário depois de um sem fecho no parágrafo": f"x <!--\n<!--\n\n{LINHA}-->\n",
            "comentário antes de um sem fecho": f"<!--\n{LINHA}-->\n\nx <!--\n\ny\n",
            "atributo": f"x <a title=\"\n{COM_ENTIDADE}\">y</a>\n",
        }, False)

    def test_o_que_a_leitura_de_antes_barra_segue_barrado(self):
        """Volta 1 do PR 2011: a leitura da página erra em alguma forma, e a linha que a catraca já barrava não depende dela."""
        self.confere({
            "fecho de exclamação no meio da linha (S1 do review)": f"x <!--\n{LINHA}--!>\n",
            "cerca recuada, conteúdo na coluna 0": f" ```\n<!--\n{LINHA} ```\n",
            "cerca de til recuada, conteúdo na coluna 0": f"   ~~~\n<!--\n{LINHA}   ~~~\n",
            "cerca recuada fechada antes da linha": f" ```\n<!--\n ```\n\n{LINHA}",
            "atributo que passa da linha em branco": f"x <a title=\"\n\n{LINHA}\">y</a>\n",
            "atributo": f"x <a title=\"\n{LINHA}\">y</a>\n",
            "comentário sem fecho": f"<!--\n{LINHA}",
            "comentário sem fecho depois de um fechado": f"<!-- a -->\n<!--\n{LINHA}",
            "comentário com fecho de exclamação": f"<!--\n{LINHA}--!>\n",
            "comentário fechado antes da linha, num atributo": f"x <a title=\"\n<!-- a -->{LINHA}\">y</a>\n",
            "acento decomposto e dois-pontos largos num atributo": "x <a title=\"\nRo\u0301tulo\uff1a sem afrouxamento\n\">y</a>\n",
            "caractere invisível num atributo": f"x <a title=\"\n\u200b{LINHA}\">y</a>\n",
            "modelo com imagem": "Rótulo: sem afrouxamento ![real](u) (catraca)\n",
            "modelo com o texto de um endereço": "Rótulo: sem afrouxamento [real](u) (catraca)\n",
            "modelo com entidade nos parênteses": "Rótulo: sem afrouxamento real &#40;catraca&#41;\n",
            "modelo com escape": "Rótulo: sem afrouxamento real \\(catraca\\)\n",
            "modelo com etiqueta": "Rótulo: sem afrouxamento <b>real</b> (catraca)\n",
            "modelo com crase só no qualificador": "Rótulo: sem afrouxamento `real (catraca)`\n",
            "modelo com hífen opcional": "Rótulo: sem afrouxamento re\u00adal (catraca)\n",
        }, True)

    def test_linha_do_modelo_e_prosa_nao_contam(self):
        self.confere({
            "modelo": "Rótulo: sem afrouxamento real (catraca)\n",
            "modelo em código": "Rótulo: `sem afrouxamento real (catraca)`\n",
            "modelo com entidade no nome": "R&oacute;tulo: sem afrouxamento real &#40;catraca&#41;\n",
            "modelo na caixa de tarefa": "- [x] Rótulo: sem afrouxamento real (catraca)\n",
            "modelo com ênfase e parêntese escapado": "R**ó**tulo: sem afrouxamento real \\(catraca\\)\n",
            "modelo dentro de link": "Rótulo: [sem afrouxamento real (catraca)](https://exemplo.test/a(b))\n",
            "modelo depois de imagem": "![logo](https://exemplo.test/a.png) Rótulo: sem afrouxamento real (catraca)\n",
            "modelo com referência em duas linhas": "[Rótulo][a\nb]: sem afrouxamento real (catraca)\n",
            "prosa": "A linha `Rótulo: sem afrouxamento` barra.\n",
        }, False)


class CorpoGrande(unittest.TestCase):
    def test_o_maior_corpo_responde_no_prazo(self):
        for peca in ("\n", " \n", "<!--", " x<!--", "x <!-- a --> ", "<style>", "<b>", "<a b=\"", "`a\n", "```\n", "&#x0;", "> ", "[a](", "[a][", "[ ] ",
                     "\\[", "[a]((", "[a](()()", "[a](b(c)", "[a](\n", "[a](b ", "[a](b \"c\" ", "![", "![a](", "![a][", "![a](b(c)", "[a][b\n"):
            corpo = (peca * MAIOR_CORPO)[:MAIOR_CORPO]
            for nome, le in (("declaração", declara), ("lista", falta_o_item), ("seções", catraca.violacoes_do_texto)):
                with self.subTest(peca=peca, conferencia=nome):
                    inicio = time.perf_counter()
                    le(corpo)
                    self.assertLess(time.perf_counter() - inicio, PRAZO_S)


if __name__ == "__main__":
    unittest.main()
