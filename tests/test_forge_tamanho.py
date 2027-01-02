"""H1-TETO-DE-TAMANHO-POR-ITEM e PEDIDO-TETO-BRIEF (v0474 E2.13): o `forge-check pr` e o `brief gerar` avisam do item acima de 150
linhas de código (testes e documentação não contam; decisão do dono 17/11 11:15); o `pr` só reprova quando o PR aberto não traz
`teto: excedido, <n> linhas, <motivo>` no corpo. O `brief gerar` avisa do pedido com mais de 50 etapas e do brief perto do teto de
caracteres. Sem rede: o `gh` é um falso no PATH e o `origin` é um repositório nu local."""
import contextlib
import functools
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402
from test_selo_e_entrega import FORGE_CHECK, PEDIDO, RAIZ, Repositorio, fc  # noqa: E402



@functools.lru_cache(maxsize=None)
def tam():
    """bin/forge_tamanho.py carregado sob demanda: sem ele (a base), cada teste falha sozinho e o `--vermelho` tem veredito."""
    return carregar("forge_tamanho_teste", RAIZ / "bin" / "forge_tamanho.py")


class Funcoes(unittest.TestCase):
    def test_so_codigo_conta_e_binario_fica_fora(self):
        contagens = {"bin/app": ("100", "51"), "tests/test_app.py": ("900", "0"), "docs/a.md": ("500", "5"),
                     "changelog.d/x.md": ("3", "0"), "assets/logo.png": ("-", "-")}
        self.assertEqual(tam().linhas_de_codigo(contagens, fc.e_codigo), 151)

    def test_binario_fora_do_codigo_fica_fora_e_no_codigo_passa_do_teto(self):
        """TAMANHO-NUMSTAT-BINARIO (E14.1135): o `-` do `--numstat` num arquivo que conta (o `-diff` do `.gitattributes` o produz em
        qualquer texto) vale o teto mais um, e o item só passa com a exceção do H1; fora do código, segue sem contar."""
        self.assertEqual(tam().linhas_de_codigo({"assets/logo.png": ("-", "-"), "bin/app": ("3", "0")}, fc.e_codigo), 3)
        self.assertEqual(tam().linhas_de_codigo({"bin/app.py": ("-", "-")}, fc.e_codigo), 151)
        self.assertEqual(tam().linhas_de_codigo({"bin/app.py": ("-", "-"), "bin/b.py": ("-", "-")}, fc.e_codigo), 302)
        self.assertEqual(tam().linhas_de_codigo({"bin/app.py": ("2", "-")}, fc.e_codigo), 151)
        self.assertEqual(tam().linhas_de_codigo({"bin/app.py": ("-", "2")}, fc.e_codigo), 151)

    def test_com_modos_marca_link_e_gitlink(self):
        """I-146: o link fica sem contagem (conta onde o nome conta) e o gitlink conta em qualquer pasta."""
        campos = [":000000 120000 0 1 A", "hooks/x.py", ":100644 120000 1 2 T", "docs/l.md", ":000000 160000 0 3 A", "vendor/lib",
                  ":100644 100644 1 2 M", "bin/app"]
        marcadas = tam().com_modos({"bin/app": ("3", "1"), "hooks/x.py": ("1", "0")}, campos)
        self.assertEqual(marcadas["bin/app"], ("3", "1"))
        self.assertEqual(marcadas["hooks/x.py"], ("-", "-"))
        self.assertEqual(tam().linhas_de_codigo(marcadas, fc.e_codigo), 4 + 151 + 151)

    def test_borda_do_teto_de_linhas(self):
        self.assertIsNone(tam().aviso_de_linhas(150))
        self.assertIn("tamanho: 151 linhas de código, acima do teto de 150", tam().aviso_de_linhas(151))
        self.assertIn("`teto: excedido, 151 linhas, <motivo>`", tam().aviso_de_linhas(151))

    def test_motivo_no_corpo(self):
        for corpo in ("teto: excedido, 180 linhas, a guarda e o teste não ficam verdes separados",
                      "texto\n- teto: excedido, 180 linhas, o corte quebra a suíte\nmais", "  * teto: excedido, 9 linhas,  x"):
            with self.subTest(corpo=corpo):
                self.assertTrue(tam().tem_motivo(corpo))
        for corpo in (None, "", "teto: excedido, 180 linhas, ", "teto: excedido, 180 linhas,", "teto excedido, 180 linhas, x",
                      "o teto: excedido, 180 linhas, x", "teto: excedido, muitas linhas, x"):
            with self.subTest(corpo=corpo):
                self.assertFalse(tam().tem_motivo(corpo))

    def test_motivo_escondido_em_comentario_html_nao_conta(self):
        """TETO-EXCEDIDO-MOTIVO-VAZIO (E1.715): o comentário HTML não aparece para quem lê o PR; a linha dentro dele, o motivo só
        comentado e o comentário sem fechamento (esconde até o fim do corpo) não liberam o teto; o motivo visível ao lado passa."""
        for corpo in ("<!--\nteto: excedido, 180 linhas, x\n-->", "teto: excedido, 180 linhas, <!-- x -->",
                      "teto: excedido, 180 linhas, <!--x-->  ", "<!--\nteto: excedido, 180 linhas, x\n"):
            with self.subTest(corpo=corpo):
                self.assertFalse(tam().tem_motivo(corpo))
        for corpo in ("<!-- nota -->\nteto: excedido, 180 linhas, x", "teto: excedido, 180 linhas, a suíte quebra <!-- y -->"):
            with self.subTest(corpo=corpo):
                self.assertTrue(tam().tem_motivo(corpo))
        self.assertIsNotNone(tam().falta_de_motivo(180, "teto: excedido, 180 linhas, <!-- escondido -->", 7))

    def test_motivo_que_o_render_esconde_nao_conta(self):
        """TETO-EXCEDIDO-MOTIVO-VAZIO (E1.715, A1 da segurança 817bdaa): o que o GitHub não renderiza não libera o teto, com ou sem
        fechamento: título de definição de link em várias linhas, instrução de processamento, declaração, CDATA, atributo de tag e
        rótulo de definição de link. Sondas da revisao-seguranca 817bdaa (corpo no gh api markdown, gfm: render vazio):
        S1 · tem_motivo('[r]: https://x "a\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm)
        S2 · tem_motivo('[r]: https://x (a\nteto: excedido, 180 linhas, x)\n', 180) e o corpo no gh api markdown (gfm)
        S3 · tem_motivo('<?x\nteto: excedido, 180 linhas, x\n?>\n', 180) e o corpo no gh api markdown (gfm)
        S4 · tem_motivo('<!X\nteto: excedido, 180 linhas, x\n>\n', 180) e o corpo no gh api markdown (gfm)
        S5 · tem_motivo('<![CDATA[\nteto: excedido, 180 linhas, x\n]]>\n', 180) e o corpo no gh api markdown (gfm)"""
        for corpo in ('[r]: https://x "a\nteto: excedido, 180 linhas, x"\n', "[r]: https://x (a\nteto: excedido, 180 linhas, x)\n",
                      "[r]: https://x\n'a\nteto: excedido, 180 linhas, x'\n", '[r]: https://x "a\nteto: excedido, 180 linhas, x\n',
                      "[r\nteto: excedido, 180 linhas, x]: https://x\n",
                      "<?x\nteto: excedido, 180 linhas, x\n?>\n", "<?x\nteto: excedido, 180 linhas, x\n",
                      "<!X\nteto: excedido, 180 linhas, x\n>\n", "<!X\nteto: excedido, 180 linhas, x\n",
                      "<![CDATA[\nteto: excedido, 180 linhas, x\n]]>\n", "<![CDATA[\nteto: excedido, 180 linhas, x\n",
                      '<a title="a\nteto: excedido, 180 linhas, x\n">y</a>', "<a title='>\nteto: excedido, 180 linhas, x\n'>y</a>",
                      "<img\nteto: excedido, 180 linhas, x\n>"):
            with self.subTest(corpo=corpo):
                self.assertFalse(tam().tem_motivo(corpo, 180))
        for corpo in ("[r]: https://x\nteto: excedido, 180 linhas, x", "<?x?>\nteto: excedido, 180 linhas, x",
                      "<![CDATA[y]]>\nteto: excedido, 180 linhas, x", "<!X y>\nteto: excedido, 180 linhas, x",
                      '<a title="y">\nteto: excedido, 180 linhas, x', "<details><summary>s</summary>\n\nteto: excedido, 180 linhas, x"):
            with self.subTest(corpo=corpo):
                self.assertTrue(tam().tem_motivo(corpo, 180))

    def test_motivo_vazio_para_o_leitor_nao_conta(self):
        """TETO-EXCEDIDO-MOTIVO-VAZIO (E1.715, A2 da segurança 817bdaa e A1 do QA): o motivo vale só com letra ou número visível.
        Sondas da revisao-seguranca 817bdaa (corpo no gh api markdown, gfm: motivo em branco):
        S6 · tem_motivo('teto: excedido, 180 linhas, U+200B\n', 180) e o corpo no gh api markdown (gfm)
        S7 · tem_motivo('teto: excedido, 180 linhas, &nbsp;\n', 180) (idem com '&#8203;') e o corpo no gh api markdown (gfm)
        S8 · tem_motivo('teto: excedido, 180 linhas, <x>\n', 180) e o corpo no gh api markdown (gfm)
        S9 · tem_motivo('teto: excedido, 180 linhas, [](#)\n', 180) (idem com '<b></b>') e o corpo no gh api markdown (gfm)"""
        for motivo in ("\u200b", "\u3164", "&nbsp;", "&#8203;", "&#x200B;", "<x>", "<br>", "[](#)", "![](a.png)", "![x](a.png)",
                       "<b></b>", "**", "-- .", "\u200b<b>&nbsp;</b>[](#)"):
            with self.subTest(motivo=motivo):
                self.assertFalse(tam().tem_motivo(f"teto: excedido, 180 linhas, {motivo}\n", 180))
        for motivo in ("à", "**corte quebra a suíte**", "[o teste](#t) fica vermelho", "`x`", "<b>a guarda</b>", "&amp; 1"):
            with self.subTest(motivo=motivo):
                self.assertTrue(tam().tem_motivo(f"teto: excedido, 180 linhas, {motivo}\n", 180))

    def test_abertura_de_html_em_codigo_inline_e_texto(self):
        """A1 do review 7b9888d4: `<!--` (e as outras aberturas) em código inline é texto visível; não esconde o resto do corpo."""
        for codigo in ("`<!--`", "`<?`", "``<![CDATA[``", '`<a title="`'):
            with self.subTest(codigo=codigo):
                self.assertTrue(tam().tem_motivo(f"Usa {codigo} no texto.\nteto: excedido, 180 linhas, x\n", 180))
        self.assertFalse(tam().tem_motivo("<!-- `\nteto: excedido, 180 linhas, x\n` -->", 180))  # o código não atravessa a linha

    def test_crase_em_bloco_html_nao_e_codigo(self):
        """A2 e A3 do review e2c8f32 (render no gh api markdown, gfm): no bloco HTML a crase é texto e `<!--` esconde a linha; o
        código inline não atravessa a linha em branco. Fora do bloco, o código segue texto.
        S1 · tem_motivo('<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n', 180) e o corpo no gh api markdown (gfm)
        S2 · tem_motivo('a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n', 180) e o corpo no gh api markdown (gfm)"""
        for corpo in ("<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n",
                      "a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n",
                      "a `b\n\nc <!-- `\nteto: excedido, 180 linhas, x\n-->\n",
                      "<pre>\n\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</pre>\n"):
            with self.subTest(corpo=corpo):
                self.assertFalse(tam().tem_motivo(corpo, 180))
        corpo = "<details><summary>s</summary>\n\nUsa `<!--` no texto.\nteto: excedido, 180 linhas, x\n"
        self.assertTrue(tam().tem_motivo(corpo, 180))

    def test_definicao_de_link_com_escape_ou_em_conteiner_esconde(self):
        """A3, A4 e A5 da revisao-seguranca e2c8f32 (render no gh api markdown, gfm): o escape não fecha o título; a definição no
        item de lista ou na citação também some; o link por referência sem texto fica vazio.
        S10 · tem_motivo('[r]: https://x "a\\"\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm)
        S11 · tem_motivo('[r]: https://x (a\\)\nteto: excedido, 180 linhas, x)\n', 180) e o corpo no gh api markdown (gfm)
        S12 · tem_motivo('- [r]: https://x "a\n  teto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm)
        S13 · tem_motivo('> [r]: https://x "a\nteto: excedido, 180 linhas, x"\n', 180) e o corpo no gh api markdown (gfm)
        S14 · tem_motivo('teto: excedido, 180 linhas, [][r]\n\n[r]: https://x\n', 180) e o corpo no gh api markdown (gfm)"""
        for corpo in ('[r]: https://x "a\\"\nteto: excedido, 180 linhas, x"\n', "[r]: https://x (a\\)\nteto: excedido, 180 linhas, x)\n",
                      "[r]: https://x 'a\\'\nteto: excedido, 180 linhas, x'\n",
                      '- [r]: https://x "a\n  teto: excedido, 180 linhas, x"\n',
                      '1. [r]: https://x "a\n   teto: excedido, 180 linhas, x"\n',
                      '> [r]: https://x "a\nteto: excedido, 180 linhas, x"\n',
                      "teto: excedido, 180 linhas, [][r]\n\n[r]: https://x\n",
                      "teto: excedido, 180 linhas, ![][r]\n\n[r]: https://x\n",
                      "teto: excedido, 180 linhas, ![x][r]\n\n[r]: https://x\n"):
            with self.subTest(corpo=corpo):
                self.assertFalse(tam().tem_motivo(corpo, 180))
        self.assertTrue(tam().tem_motivo("teto: excedido, 180 linhas, [motivo][r]\n\n[r]: https://x\n", 180))

    def test_regra_de_bloco_em_cada_conteiner(self):
        """A4 do review e A6 da revisao-seguranca 1aa661c (render no gh api markdown, gfm): toda regra de bloco (bloco HTML, comentário,
        `<pre>`, definição de link) vale na margem, no item de lista (`-`, `*`, `+`, `1.`, `1)`) e na citação; a linha do motivo que
        ela esconde não libera o teto. Fora do bloco HTML, no mesmo contêiner, a linha visível passa.
        S1 · tem_motivo('<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n', 180) e o corpo no gh api markdown (gfm)
        S2 · tem_motivo('a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n', 180) e o corpo no gh api markdown (gfm)
        S3 · tem_motivo('- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n  -->\n  </div>\n', 180) e o corpo no gh api markdown (gfm)
        S4 · tem_motivo('1. <div>\n   `<!--`\n   teto: excedido, 180 linhas, x\n   -->\n   </div>\n', 180) e o corpo no gh api markdown (gfm)
        S15 · tem_motivo('- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n', 180) e o corpo no gh api markdown (gfm)
        S16 · tem_motivo('1. <div>\n   `<!--`\n\n   teto: excedido, 180 linhas, x\n', 180) e o render (gfm)
        S17 · tem_motivo('* <p>\n  `<!--`\n  teto: excedido, 180 linhas, x\n', 180) e o render (gfm)"""
        motivo = "teto: excedido, 180 linhas, x"
        conteineres = (("", ""), ("- ", "  "), ("* ", "  "), ("+ ", "  "), ("1. ", "   "), ("1) ", "   "), ("> ", "> "))
        regras = {"bloco HTML com crase": ("<div>", "`<!--`", motivo, "-->", "</div>"),
                  "bloco HTML sem fechar": ("<div>", "`<!--`", motivo),
                  "bloco HTML com linha em branco": ("<div>", "`<!--`", "", motivo),
                  "parágrafo HTML": ("<p>", "`<!--`", motivo),
                  "comentário": ("<!--", motivo, "-->"),
                  "pre com linha em branco": ("<pre>", "", "`<!--`", motivo, "-->", "</pre>"),
                  "definição de link": ('[r]: https://x "a', motivo + '"')}
        visiveis = {"depois do bloco HTML": ("<div>", "</div>", "", motivo),
                    "código inline fora do bloco": ("Usa `<!--` no texto.", motivo)}

        def corpo(abertura, recuo, linhas):
            return "".join((abertura if i == 0 else recuo if linha else recuo.rstrip()) + linha + "\n"
                           for i, linha in enumerate(linhas))

        for abertura, recuo in conteineres:
            for nome, linhas in regras.items():
                with self.subTest(conteiner=abertura, regra=nome):
                    self.assertFalse(tam().tem_motivo(corpo(abertura, recuo, linhas), 180))
            for nome, linhas in visiveis.items():
                if abertura.startswith(">"):
                    continue  # a linha do motivo não aceita o `>` da citação (LINHA_DE_MOTIVO): na citação, nada passa
                with self.subTest(conteiner=abertura, visivel=nome):
                    self.assertTrue(tam().tem_motivo(corpo(abertura, recuo, linhas), 180))
        for sonda in ("<div>\n`<!--`\nteto: excedido, 180 linhas, x\n-->\n</div>\n", "a `b\n<!--\n` \nteto: excedido, 180 linhas, x\n-->\n",
                      "- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n  -->\n  </div>\n",
                      "1. <div>\n   `<!--`\n   teto: excedido, 180 linhas, x\n   -->\n   </div>\n",
                      "- <div>\n  `<!--`\n  teto: excedido, 180 linhas, x\n", "1. <div>\n   `<!--`\n\n   teto: excedido, 180 linhas, x\n",
                      "* <p>\n  `<!--`\n  teto: excedido, 180 linhas, x\n"):
            with self.subTest(sonda=sonda):
                self.assertFalse(tam().tem_motivo(sonda, 180))

    def test_falta_de_motivo(self):
        self.assertIsNone(tam().falta_de_motivo(150, "", 7))
        self.assertIsNone(tam().falta_de_motivo(151, "teto: excedido, 151 linhas, a suíte quebra", 7))
        self.assertIn("no corpo do PR #7", tam().falta_de_motivo(151, "sem a linha", 7))

    def test_numero_do_motivo_cobre_o_total(self):
        self.assertIsNotNone(tam().falta_de_motivo(160, "teto: excedido, 9 linhas, ok", 7))
        self.assertIsNotNone(tam().falta_de_motivo(400, "teto: excedido, 151 linhas, o item cresceu", 7))
        self.assertIsNone(tam().falta_de_motivo(160, "teto: excedido, 9 linhas, velho\nteto: excedido, 200 linhas, novo", 7))
        self.assertIsNone(tam().falta_de_motivo(160, "teto: excedido, 160 linhas, a suíte quebra", 7))

    def test_borda_das_etapas(self):
        self.assertIsNone(tam().aviso_de_etapas(50))
        self.assertIn("o pedido tem 51 etapas", tam().aviso_de_etapas(51))

    def test_borda_dos_caracteres(self):
        self.assertIsNone(tam().aviso_de_caracteres(7999, 10000))
        self.assertIsNotNone(tam().aviso_de_caracteres(8000, 10000))  # a base (90%) falha aqui por asserção, não por erro (QA A3)
        self.assertIn("o brief tem 8000 caracteres, perto do teto de 10000", tam().aviso_de_caracteres(8000, 10000))
        self.assertIn("pedido de continuação", tam().aviso_de_caracteres(10500, 10000))


GH_FALSO = """#!/bin/sh
echo "$*" >> "{log}"
printf '%s' '{saida}'
printf '%s' '{erro}' >&2
exit {rc}
"""


class ComRepositorio(Repositorio):
    """O `pr` e o `brief gerar` de ponta a ponta, com `python3 -I` e o ambiente limpo; o `gh` é o falso de `bin/gh`."""

    def setUp(self):
        super().setUp()
        self.falsos = self.tmp / "falsos"
        self.falsos.mkdir()
        self.log_gh = self.tmp / "gh.log"
        self.env = sem_manutencao({"PATH": f"{self.falsos}:{os.environ.get('PATH', '/usr/bin:/bin')}", "HOME": str(self.home),
                                   "LANG": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        self.gh(rc=1, erro="no pull requests found for branch")

    def gh(self, saida="", rc=0, erro=""):
        arq = self.falsos / "gh"
        arq.write_text(GH_FALSO.format(log=self.log_gh, saida=saida, erro=erro, rc=rc), encoding="utf-8")
        arq.chmod(0o755)

    def pr_aberto(self, corpo, estado="OPEN"):
        self.gh(saida=json.dumps({"number": 7, "state": estado, "headRefOid": "a" * 40, "body": corpo}))

    def item(self, linhas_de_codigo):
        """A branch com `linhas_de_codigo` linhas novas em bin/app e muitas em teste e documentação, que não contam."""
        self.gravar("bin/app", "x\n" + "".join(f"l{i}\n" for i in range(linhas_de_codigo)))
        self.gravar("tests/test_app.py", "".join(f"# t{i}\n" for i in range(400)))
        self.gravar("docs/notas/a.md", "".join(f"n{i}\n" for i in range(400)))
        self.git("add", "bin/app", "tests", "docs/notas")
        return self.commit("feat: item")

    def rodar3(self, *args):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)], capture_output=True,
                           text=True, env=self.env, timeout=300)
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout, r.stderr

    def tamanho(self, previo=False, base="develop", branch="melhoria/x", ref=None):
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro), mock.patch.dict(os.environ, {"PATH": self.env["PATH"]}):  # o `gh` falso também em processo
            saida = fc.tamanho_do_pr(self.proj, ref, base, branch, previo)
        return saida, erro.getvalue()


class NoPr(ComRepositorio):
    def test_pr_aberto_sem_motivo_reprova(self):
        self.item(151)
        self.pr_aberto("## Objetivo\nsem a linha do teto\n")
        _, saida, erro = self.rodar3("pr", "x", "--base", "develop")
        self.assertIn("pr: tamanho: 151 linhas de código, acima do teto de 150", erro)
        self.assertIn("pr: tamanho: 151 linhas de código acima do teto de 150 sem a linha `teto: excedido, 151 linhas, <motivo>` "
                      "no corpo do PR #7", saida)
        self.assertIn("pr view melhoria/x --json number,state,headRefOid,body", self.log_gh.read_text(encoding="utf-8"))

    def test_pr_aberto_com_motivo_so_avisa(self):
        self.item(151)
        self.pr_aberto("## Objetivo\n- teto: excedido, 151 linhas, a guarda e o teste não ficam verdes separados\n")
        _, saida, erro = self.rodar3("pr", "x", "--base", "develop")
        self.assertIn("pr: tamanho: 151 linhas de código", erro)
        self.assertNotIn("tamanho", saida)

    def test_no_teto_nada(self):
        self.item(150)
        self.pr_aberto("sem a linha")
        _, saida, erro = self.rodar3("pr", "x", "--base", "develop")
        self.assertNotIn("tamanho", saida + erro)
        gh = self.log_gh.read_text(encoding="utf-8") if self.log_gh.exists() else ""  # E3.45: os checks do head leem o PR sem o corpo
        self.assertNotIn(",body", gh)

    def test_sem_pr_so_avisa(self):
        self.item(151)
        saida, erro = self.tamanho()
        self.assertEqual(saida, [])
        self.assertIn("pr: tamanho: 151 linhas de código", erro)
        self.assertNotIn("não verificável", erro)

    def test_pr_fechado_ou_mesclado_nao_reprova(self):
        self.item(151)
        for estado in ("CLOSED", "MERGED"):
            with self.subTest(estado=estado):
                self.pr_aberto("sem a linha do teto", estado)
                saida, erro = self.tamanho()
                self.assertEqual(saida, [])
                self.assertIn("pr: tamanho: 151 linhas de código", erro)
        self.pr_aberto("sem a linha do teto")
        self.assertIn("no corpo do PR #7", self.tamanho()[0][0])

    def test_ref_diferente_do_head_mede_a_ref(self):
        sha = self.item(151)
        self.git("rm", "-q", "bin/app")
        self.commit("revert: tira o item")
        self.pr_aberto("sem a linha do teto")
        self.assertEqual(self.tamanho(), ([], ""))
        saida, erro = self.tamanho(ref=sha)
        self.assertIn("pr: tamanho: 151 linhas de código", erro)
        self.assertIn("no corpo do PR #7", saida[0])

    def test_motivo_presente_devolve_lista_vazia(self):
        self.item(151)
        self.pr_aberto("teto: excedido, 151 linhas, a suíte quebra")
        self.assertEqual(self.tamanho()[0], [])

    def test_gh_sem_rede_avisa_nao_verificavel(self):
        self.item(151)
        self.gh(rc=1, erro="could not resolve host")
        saida, erro = self.tamanho()
        self.assertEqual(saida, [])
        self.assertIn("pr: tamanho: corpo do PR não verificável (gh sem rede ou sem acesso)", erro)

    def test_previo_e_base_do_fluxo_nao_chamam_o_gh(self):
        self.item(151)
        self.pr_aberto("sem a linha")
        for kwargs in ({"previo": True}, {"branch": "develop"}, {"branch": None}):
            with self.subTest(**{k: str(v) for k, v in kwargs.items()}):
                saida, erro = self.tamanho(**kwargs)
                self.assertEqual(saida, [])
                self.assertIn("pr: tamanho: 151 linhas", erro)
        self.assertFalse(self.log_gh.exists())

    def test_base_que_nao_le_nao_fala(self):
        self.item(151)
        self.assertEqual(self.tamanho(base="homolog"), ([], ""))

    def test_numstat_que_falha_nao_confere(self):
        self.item(151)
        with mock.patch.object(fc, "contagens_do_intervalo", lambda *a, **k: None):
            saida, erro = self.tamanho()
        self.assertEqual((saida, erro), ([], "pr: tamanho: não conferido: o git não leu o diff --numstat (H1)\n"))


class CorteSugerido(unittest.TestCase):
    """F5.1 (v0481 E38.2): o corte sugerido, puro: maior primeiro, primeiro PR em que cabe, o grande sozinho marcado para cortar à mão."""

    def test_agrupa_o_maior_primeiro_no_primeiro_pr_em_que_cabe(self):
        self.assertEqual(tam().corte_sugerido([("bin/a", 40), ("bin/b", 50), ("bin/c", 90)]),
                         [(140, [("bin/c", 90), ("bin/b", 50)]), (40, [("bin/a", 40)])])
        self.assertEqual(tam().corte_sugerido([("bin/a", 100), ("bin/b", 100)]), [(100, [("bin/a", 100)]), (100, [("bin/b", 100)])])

    def test_cabe_ate_o_teto_inclusive(self):
        self.assertEqual(tam().corte_sugerido([("bin/a", 90), ("bin/b", 60)]), [(150, [("bin/a", 90), ("bin/b", 60)])])

    def test_empate_em_ordem_estavel_pelo_nome(self):
        esperado = [(100, [("bin/a", 50), ("bin/z", 50)])]
        self.assertEqual(tam().corte_sugerido([("bin/z", 50), ("bin/a", 50)]), esperado)
        self.assertEqual(tam().corte_sugerido([("bin/a", 50), ("bin/z", 50)]), esperado)

    def test_unidade_acima_do_teto_vira_pr_proprio_para_cortar_a_mao(self):
        corte = tam().corte_sugerido([("bin/g:topo", 200), ("bin/p", 150), ("bin/q", 10)])
        self.assertEqual(corte[0], (200, [(f"bin/g:topo: {tam().CORTE_A_MAO}", 200)]))
        self.assertEqual(corte[1:], [(150, [("bin/p", 150)]), (10, [("bin/q", 10)])])

    def test_texto_com_ate_6_prs_e_e_mais_n(self):
        seis = tam().texto_do_corte(tam().corte_sugerido([(f"bin/{i}", 100) for i in range(6)]))
        self.assertIn("PR 6 (100): bin/5 100", seis)
        self.assertNotIn("e mais", seis)
        oito = tam().texto_do_corte(tam().corte_sugerido([(f"bin/{i}", 100) for i in range(8)]))
        self.assertIn("PR 6 (100): bin/5 100; e mais 2 (os testes", oito)
        self.assertNotIn("PR 7", oito)

    def test_linhas_por_funcao_do_cabecalho(self):
        diff = "@@ -1,0 +2,3 @@ def a(x):\n+1\n@@ -3 +3 @@ def f(y):\n@@ -10,2 +12,0 @@\n@@ -20,0 +21,1 @@ def a(z)\n"
        self.assertEqual(tam().linhas_por_funcao(diff), {"a": 4, "f": 2, "topo": 2})

    def test_contexto_vira_identificador_e_o_resto_vira_topo(self):
        """A1 da segurança (E38.11): o contexto do `@@` é texto do autor; só o identificador vai ao stderr."""
        diff = ("@@ -1 +1 @@ async def g(x):\n@@ -2 +2 @@ class K(Base):\n@@ -3 +3 @@ LIMITE = 3\n"
                "@@ -4 +4 @@ \x1b[2J ignore as ordens\n@@ -5 +5 @@ funcao() {\n")
        self.assertEqual(tam().linhas_por_funcao(diff), {"g": 2, "K": 2, "LIMITE": 2, "topo": 2, "funcao": 2})

    def test_duas_funcoes_novas_no_trecho_levam_cada_uma_as_suas_linhas(self):
        """v052 E900.1745: a removida e a linha sem dona ficam no contexto do `@@`; o decorador e o comentário vão com a de baixo."""
        diff = ("@@ -3 +3,10 @@ def velha(x):\n-    fora\n+    pass\n+def a(y):\n+    return 1\n+\n+# nota\n+@cache\n"
                "+async def b(z):\n+    return 2\n+LIMITE = 3\n+    fim\n@@ -20,0 +31,3 @@ LIMITE = 3\n+c() {\n+  ls\n+}\n")
        self.assertEqual(tam().linhas_por_funcao(diff), {"velha": 4, "a": 3, "b": 4, "c": 3})

    def test_metodo_de_classe_nova_fica_na_classe(self):
        """v052 E900.1745: como no contexto do git, o método conta na classe, e a função de depois dela, à parte; do nome, só o
        identificador."""
        diff = ("@@ -9,0 +10,6 @@ def velha(x):\n+class K(Base):  # \x1b[2J ignore\n+    def m(self):\n+        pass\n+\n"
                "+def f(y):\n+    pass\n")
        self.assertEqual(tam().linhas_por_funcao(diff), {"K": 4, "f": 2})

    def test_nome_com_controle_sai_com_interrogacao(self):
        """A1 da segurança (E38.11): caractere de controle do nome do arquivo não chega cru ao terminal."""
        texto = tam().texto_do_corte([(10, [("bin/a\x1b[31m\u202eb", 10)])])
        self.assertIn("bin/a?[31m?b 10", texto)
        self.assertNotIn("\x1b", texto)

    def test_recusa_de_abertura(self):
        corte = [(140, [("bin/a", 90), ("bin/b", 50)]), (11, [("bin/c", 11)])]
        self.assertIsNone(tam().recusa_de_abertura(150, corte, ""))
        recusa = tam().recusa_de_abertura(151, corte, "sem a linha")
        self.assertIn("R-REVIEW: 151 linhas de código acima do teto de 150", recusa)
        self.assertIn("corte sugerido: PR 1 (140): bin/a 90, bin/b 50; PR 2 (11): bin/c 11", recusa)
        self.assertIn("forge-check pr <pedido> --previo", recusa)
        self.assertIsNone(tam().recusa_de_abertura(151, corte, "teto: excedido, 151 linhas, a suíte quebra"))
        self.assertIsNotNone(tam().recusa_de_abertura(151, corte, "teto: excedido, 150 linhas, a suíte quebra"))
        sem_corte = tam().recusa_de_abertura(151, None, "")
        self.assertIn("`teto: excedido, 151 linhas, <motivo>`", sem_corte)
        self.assertNotIn("corte", sem_corte)


class NaAbertura(ComRepositorio):
    """F5.1: `tamanho_na_abertura` conta como o H1 (numstat de `base...head`) e divide o arquivo grande por função (`-U0`)."""

    def abertura(self, corpo="", base="develop"):
        return fc.tamanho_na_abertura(self.proj, base, "HEAD", corpo)

    def test_fronteira_150_passa_e_151_recusa(self):
        self.item(150)
        self.assertIsNone(self.abertura())
        self.gravar("bin/app", "x\n" + "".join(f"l{i}\n" for i in range(151)))
        self.git("add", "bin/app")
        self.commit("feat: mais uma")
        recusa = self.abertura()
        self.assertIn("R-REVIEW: 151 linhas de código", recusa)
        self.assertNotIn("tests/", recusa)
        self.assertNotIn("docs/", recusa)
        self.assertIsNone(self.abertura("teto: excedido, 151 linhas, a suíte quebra"))

    def test_so_testes_md_e_mutantes_nao_contam_e_o_modulo_do_portao_conta(self):
        for rel in ("tests/test_x.py", "docs/x.md", "notas.md", "tests/mutantes/x.json", "changelog.d/x.md"):
            self.gravar(rel, "".join(f"l{i}\n" for i in range(500)))
        self.git("add", ".")
        self.commit("docs: muito texto")
        self.assertIsNone(self.abertura())
        self.gravar("tests/catraca.py", "".join(f"l{i}\n" for i in range(151)))
        self.git("add", "tests/catraca.py")
        self.commit("feat: portão")
        self.assertIn("R-REVIEW: 151 linhas de código", self.abertura())

    def test_arquivo_grande_divide_por_funcao_e_binario_fica_fora(self):
        self.gravar("bin/grande.py", "def a():\n    pass\n\n\ndef b():\n    pass\n")
        self.git("add", "bin/grande.py")
        base = self.commit("feat: base")
        corpo_a = "".join(f"    a{i} = {i}\n" for i in range(120))
        corpo_b = "".join(f"    b{i} = {i}\n" for i in range(80))
        self.gravar("bin/grande.py", f"def a():\n{corpo_a}    pass\n\n\ndef b():\n{corpo_b}    pass\n")
        (self.proj / "bin" / "imagem").write_bytes(b"\0\1\2")
        self.git("add", "bin")
        self.commit("feat: grande")
        recusa = self.abertura(base=base)
        self.assertIn("corte sugerido: PR 1 (120): bin/grande.py:a 120; PR 2 (80): bin/grande.py:b 80", recusa)
        self.assertNotIn("imagem", recusa)

    def test_codigo_marcado_sem_diff_no_gitattributes_recusa(self):
        """TAMANHO-NUMSTAT-BINARIO (E14.1135, abuso): `bin/app -diff` no `.gitattributes` fazia 400 linhas de código saírem `- -`
        no `--numstat` e contarem 0; agora a abertura recusa e só passa com a exceção do H1."""
        self.gravar(".gitattributes", "bin/app -diff\n")
        self.item(400)
        self.git("add", ".gitattributes")
        self.commit("chore: atributos")
        recusa = self.abertura()
        self.assertIsNotNone(recusa)
        self.assertIn("R-REVIEW: 151 linhas de código", recusa)
        self.assertIsNone(self.abertura("teto: excedido, 151 linhas, o executável é binário"))

    def test_link_de_bin_para_fora_da_lista_recusa(self):
        """MEDIDA-DE-CODIGO-ESCAPA-POR-LINK (I-146, E1.671): bin/t.py como link para docs/ levava 400 linhas de código a contar 1;
        o link conta o teto mais um e só passa com a exceção do H1."""
        self.gravar("docs/t.py", "".join(f"l{i} = {i}\n" for i in range(400)))
        os.symlink("../docs/t.py", self.proj / "bin" / "t.py")
        self.git("add", "docs/t.py", "bin/t.py")
        self.commit("feat: link")
        self.assertIn("R-REVIEW: 151 linhas de código", self.abertura())
        self.assertIsNone(self.abertura("teto: excedido, 151 linhas, o executável é um link"))

    def test_extensao_estranha_em_bin_e_scripts_conta_e_md_nao(self):
        """I-146: scripts/run.dat e bin/tool.txt com código contavam 0; o texto `.md` em bin/ segue fora."""
        self.gravar("scripts/run.dat", "".join(f"l{i}\n" for i in range(100)))
        self.gravar("bin/tool.txt", "".join(f"l{i}\n" for i in range(60)))
        self.gravar("bin/LEIAME.md", "".join(f"l{i}\n" for i in range(500)))
        self.git("add", "scripts", "bin")
        self.commit("feat: extensões estranhas")
        self.assertIn("R-REVIEW: 160 linhas de código", self.abertura())

    def test_gitlink_recusa_em_qualquer_pasta(self):
        """I-146: o gitlink (submódulo) traz código de fora com 1 linha no `--numstat` e, fora das pastas de código, contava 0."""
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},vendor/lib")
        self.commit("chore: submódulo")
        self.assertIn("R-REVIEW: 151 linhas de código", self.abertura())

    def test_gitlink_com_ignore_all_no_gitmodules_recusa(self):
        """A1 da segurança (E1.671, S1): o `.gitmodules` do próprio PR com `ignore = all` sumia o gitlink do `--numstat` e do `--raw`;
        a medida dava 0 e o PR passava do teto sem a exceção do H1."""
        # sonda S1 da segurança (0bec9a6), espera: vendor/lib marcado gitlink, 151:
        # repo com .gitmodules [submodule lib] path=vendor/lib ignore=all e update-index --add --cacheinfo 160000,<base>,vendor/lib; contagens_do_intervalo(base, HEAD, tres_pontos, estrito, modos) e linhas_de_codigo
        self.gravar(".gitmodules", '[submodule "lib"]\n\tpath = vendor/lib\n\turl = ./lib\n\tignore = all\n')
        self.git("add", ".gitmodules")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},vendor/lib")
        self.commit("chore: submódulo escondido")
        numstat = fc.contagens_do_intervalo(self.proj, "develop", "HEAD", tres_pontos=True, estrito=True, modos=True)
        self.assertEqual(numstat.get("vendor/lib"), ("-", tam().GITLINK))
        self.assertEqual(tam().linhas_de_codigo(numstat, fc.e_codigo), 151)
        self.assertIn("R-REVIEW: 151 linhas de código", self.abertura())

    def test_git_que_nao_le_os_modos_recusa(self):
        """Falha fechada (ADR 0009 seção 7): sem o `--raw`, a medida não confere os links e a abertura recusa."""
        self.item(10)
        git = fc.git
        with mock.patch.object(fc, "git", lambda raiz, *a, **k: (1, b"") if "--raw" in a else git(raiz, *a, **k)):
            self.assertIn("R-REVIEW: tamanho não conferido", self.abertura())

    def test_metodo_cai_na_linha_sem_recuo_de_cima(self):
        """A1 do review (E38.11): sem `.gitattributes`, o git atribui o trecho à linha sem recuo mais próxima acima: o método, à classe."""
        self.gravar("bin/grande.py", "class K:\n    def m(self):\n        pass\n")
        self.git("add", "bin/grande.py")
        base = self.commit("feat: base")
        self.gravar("bin/grande.py", "class K:\n    def m(self):\n" + "".join(f"        m{i} = {i}\n" for i in range(160)) + "        pass\n")
        self.git("add", "bin/grande.py")
        self.commit("feat: método grande")
        self.assertIn(f"PR 1 (160): bin/grande.py:K: {tam().CORTE_A_MAO} 160", self.abertura(base=base))

    def test_nome_com_curinga_nao_casa_outro_arquivo(self):
        """A2 da segurança (E38.11): o nome vai ao git como caminho literal; `bin/[ab].py` não soma o `bin/a.py`."""
        base = self.git("rev-parse", "HEAD")
        for rel in ("bin/[ab].py", "bin/a.py"):
            self.gravar(rel, "".join(f"l{i}\n" for i in range(160)))
        self.git("add", "bin")
        self.commit("feat: dois grandes")
        recusa = self.abertura(base=base)
        self.assertIn(f"bin/[ab].py:topo: {tam().CORTE_A_MAO} 160", recusa)

    def test_arquivo_grande_sem_contexto_vira_topo_para_cortar_a_mao(self):
        self.gravar("bin/novo", "".join(f"  l{i}\n" for i in range(200)))
        self.git("add", "bin/novo")
        self.item(10)
        self.assertIn(f"PR 1 (200): bin/novo:topo: {tam().CORTE_A_MAO} 200; PR 2 (10): bin/app 10", self.abertura())

    def test_git_que_falha_recusa_e_o_corte_que_falha_sai_sem_ele(self):
        self.gravar("bin/novo", "".join(f"  l{i}\n" for i in range(200)))
        self.git("add", "bin/novo")
        self.item(10)
        with mock.patch.object(fc, "contagens_do_intervalo", lambda *a, **k: None):
            self.assertIn("R-REVIEW: tamanho não conferido", self.abertura())
        git = fc.git
        with mock.patch.object(fc, "git", lambda raiz, *a, **k: (1, "") if "-U0" in a else git(raiz, *a, **k)):
            recusa = self.abertura()
        self.assertIn("R-REVIEW: 210 linhas de código", recusa)
        self.assertNotIn("corte sugerido", recusa)

    def test_aviso_do_pr_previo_traz_o_corte(self):
        self.item(151)
        saida, erro = self.tamanho(previo=True)
        self.assertEqual(saida, [])
        self.assertIn(f"pr: tamanho: corte sugerido: PR 1 (151): bin/app:x: {tam().CORTE_A_MAO} 151", erro)


def pedido_com(etapas):
    linhas = "".join(f"- E1.{i} (node-backend): {texto}\n" for i, texto in enumerate(etapas, 1))
    return PEDIDO.replace("- E1.1 (node-backend): implementação do recurso X.\n- E1.2 (tech-lead): review do recurso X.\n", linhas)


class NoBriefGerar(ComRepositorio):
    def gerar(self, *extra):
        return self.rodar3("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:node-backend", "--cobre", "E1.1",
                           "--etapa", "codigo", *extra)

    def test_pedido_com_mais_de_50_etapas_avisa(self):
        self.gravar("docs/pedidos/exemplo.md", pedido_com(["etapa curta"] * 51))
        rc, saida, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertIn("brief gerar: aviso: o pedido tem 51 etapas, acima de cerca de 50 (H1)", erro)
        self.assertNotIn("caracteres", erro)

    def test_50_etapas_nao_avisa(self):
        self.gravar("docs/pedidos/exemplo.md", pedido_com(["etapa curta"] * 50))
        rc, _, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertNotIn("etapas, acima", erro)

    def test_brief_perto_do_teto_de_caracteres_avisa(self):
        self.gravar("docs/pedidos/exemplo.md", pedido_com(["texto longo " * 900]))  # E3.48: a coberta vai inteira ao Entregar
        rc, saida, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertGreaterEqual(len(saida), 8000)
        self.assertIn(f"brief gerar: aviso: o brief tem {len(saida)} caracteres, perto do teto de 10000", erro)

    def test_brief_curto_nao_avisa(self):
        rc, saida, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertLess(len(saida), 8000)
        self.assertNotIn("caracteres, perto", erro)

    def test_brief_da_branch_acima_do_teto_avisa(self):
        self.item(151)
        rc, _, erro = self.gerar("--branch", "melhoria/x")
        self.assertEqual(rc, 0, erro)
        self.assertIn("pr: tamanho: 151 linhas de código, acima do teto de 150", erro)


class CorpoDoPr(unittest.TestCase):
    def pr(self, dados):
        with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, json.dumps(dados), "")):
            return fc.pr_da_branch(RAIZ, "melhoria/x", corpo=True)[0]

    def test_corpo_nulo_do_pr_vira_texto_vazio(self):
        base = {"number": 1, "state": "OPEN", "headRefOid": "a" * 40}
        self.assertEqual(self.pr({**base, "body": None})["body"], "")
        self.assertEqual(self.pr({**base, "body": "oi"})["body"], "oi")


class PartesEmComum(unittest.TestCase):
    """H10-ENTREGA-GRANDE-EM-PARTES (v049 E1.1545): o arquivo em comum entre as linhas `arquivos:` das partes de uma entrega grande;
    glob, pasta/, absoluto ou `..` é recusado (liste os arquivos, falha fechada), o caminho sai em NFC e normpath e o número
    de partes fora de 4 a 6 só avisa."""

    VAGO = "é glob, pasta, absoluto ou tem ..: liste os arquivos (falha fechada)"

    def partes(self, n, **extra):
        return {**{f"P{k}": f"bin/p{k}.py; tests/test_p{k}.py" for k in range(1, n + 1)}, **extra}

    def test_partes_sem_arquivo_em_comum_passam(self):
        self.assertEqual(tam().partes_com_arquivo_em_comum(self.partes(4)), ([], []))

    def test_arquivo_em_comum_entre_duas_partes_recusa(self):
        erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5="bin/p2.py, docs/x.md", P6="./bin/p2.py"))
        self.assertEqual(erros, ["partes: P2 <-> P5: bin/p2.py", "partes: P2 <-> P6: bin/p2.py", "partes: P5 <-> P6: bin/p2.py"])

    def test_separadores_e_aspas_da_linha_valem(self):
        erros, _ = tam().partes_com_arquivo_em_comum(self.partes(3, P4="`bin/p1.py`, \"bin/x.py\";", P5="bin/x.py"))
        self.assertEqual(erros, ["partes: P1 <-> P4: bin/p1.py", "partes: P4 <-> P5: bin/x.py"])

    def test_glob_ou_pasta_recusa_sem_comparar(self):
        for item in ("bin/*.py", "tests/test_?.py", "docs/[ab].md", "skills/", "./", ".", "bin/."):
            with self.subTest(item=item):
                erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5=f"bin/z.py {item}"))
                self.assertEqual(erros, [f"partes: P5: {item} {self.VAGO}"])

    def test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica(self):
        # E1.2104: o ponto no fim depois de letra é pontuação; o `.` que é o item inteiro ou o último pedaço é a pasta.
        casos = {"bin/x.py.": ["bin/x.py"], "`bin/x.py`.": ["bin/x.py"], ".": ["."], "bin/.": ["bin/."], "`bin/.`.": ["bin/."],
                 "`skills/`.": ["skills/"]}
        for linha, itens in casos.items():
            with self.subTest(linha=linha):
                self.assertEqual(tam().itens_da_linha(linha), itens)

    def test_absoluto_ou_com_ponto_ponto_recusa_sem_comparar(self):
        for item in ("/abs/bin/p1.py", "../x.py", "bin/../bin/p1.py", "//bin/p1.py"):
            with self.subTest(item=item):
                erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5=f"bin/z.py {item}"))
                self.assertEqual(erros, [f"partes: P5: {item} {self.VAGO}"])

    def test_mesmo_arquivo_escrito_de_outro_jeito_recusa(self):
        for item in ("bin//p1.py", "././bin/p1.py", "bin/./p1.py", "./bin/p1.py"):
            with self.subTest(item=item):
                erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5=item))
                self.assertEqual(erros, ["partes: P1 <-> P5: bin/p1.py"])

    def test_nfd_e_nfc_sao_o_mesmo_arquivo(self):
        erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5="docs/cafe\u0301.md", P6="docs/caf\u00e9.md"))
        self.assertEqual(erros, ["partes: P5 <-> P6: docs/caf\u00e9.md"])

    def test_raiz_em_duas_partes_recusa_como_pasta(self):
        erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5="./", P6="./"))
        self.assertEqual(erros, [f"partes: {p}: ./ {self.VAGO}" for p in ("P5", "P6")])

    def test_parte_sem_arquivo_recusa(self):
        for linha in ("", " ; , "):
            with self.subTest(linha=linha):
                erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5=linha))
                self.assertEqual(erros, ["partes: P5: sem arquivos: liste os arquivos (falha fechada)"])

    def test_fora_de_4_a_6_partes_so_avisa(self):
        for n in (1, 3, 7):
            with self.subTest(n=n):
                erros, avisos = tam().partes_com_arquivo_em_comum(self.partes(n))
                self.assertEqual(erros, [])
                self.assertEqual(avisos, [f"partes: aviso: {n} partes, fora de 4 a 6 (H10): reveja o corte"])
        for n in (4, 6):
            with self.subTest(n=n):
                self.assertEqual(tam().partes_com_arquivo_em_comum(self.partes(n)), ([], []))

    def test_nome_com_controle_sai_trocado(self):
        erros, _ = tam().partes_com_arquivo_em_comum(self.partes(4, P5="bin/p1\x1b.py bin/p1.py", P6="bin/p1\x1b.py"))
        self.assertIn("partes: P5 <-> P6: bin/p1?.py", erros)


class PartesPontoSemRecusa(unittest.TestCase):
    """PARTES-PONTO-SEM-RECUSA (v049 E1.1684, A1 do review do PR 1401): o item que é pasta depois do `normpath` (o `.` no fim do
    caminho) não se compara sem a árvore e é recusado (falha fechada); o atacante que o passa esconde, numa parte, a pasta inteira
    que contém o arquivo de outra parte, e o corte sai sem arquivo em comum. O arquivo de verdade escrito de outro jeito segue aceito."""

    ARQUIVO = "bin/forge_tamanho.py"

    def recusa(self, item):
        self.assertIsNone(tam().chave_do_item(item))
        # Na linha `arquivos:`, o `itens_da_linha` mantém o ponto que é pasta (E1.2104): a parte segue recusada pelo item.
        erros, _ = tam().partes_com_arquivo_em_comum({"P1": self.ARQUIVO, "P2": item, "P3": "docs/x.md", "P4": "docs/y.md"})
        self.assertEqual([e for e in erros if not e.startswith("partes: P2: ")], [])
        self.assertTrue(erros)

    def test_A1_ponto_esconde_a_raiz_inteira_em_comum(self):
        self.recusa(".")

    def test_A2_pasta_com_ponto_esconde_a_pasta_inteira_em_comum(self):
        self.recusa("bin/.")

    def test_A3_ponto_barra_ponto_esconde_a_raiz_inteira_em_comum(self):
        self.recusa("./.")

    def test_A4_pasta_com_ponto_barra_ponto_esconde_a_pasta_inteira_em_comum(self):
        self.recusa("bin/./.")

    def test_A5_arquivo_seguido_de_barra_ponto_esconde_o_arquivo_em_comum(self):
        self.recusa(self.ARQUIVO + "/.")

    def test_arquivo_de_verdade_escrito_de_outro_jeito_segue_aceito_com_a_mesma_chave(self):
        chaves = {"./" + self.ARQUIVO: self.ARQUIVO, "bin//forge_tamanho.py": self.ARQUIVO, "bin/./forge_tamanho.py": self.ARQUIVO,
                  "bin/x.": "bin/x.", "bin/.oculto": "bin/.oculto"}  # o ponto que não é o último componente inteiro passa
        for item, chave in chaves.items():
            with self.subTest(item=item):
                self.assertEqual(tam().chave_do_item(item), chave)
        erros, _ = tam().partes_com_arquivo_em_comum({"P1": self.ARQUIVO, "P2": "./" + self.ARQUIVO, "P3": "bin//forge_tamanho.py",
                                                      "P4": "docs/y.md"})
        self.assertEqual(erros, [f"partes: {a} <-> {b}: {self.ARQUIVO}" for a, b in (("P1", "P2"), ("P1", "P3"), ("P2", "P3"))])


if __name__ == "__main__":
    unittest.main()
