"""ROTULO-CANCELA-CATRACA (v048 E14.1322): pôr ou tirar o rótulo não cancela a rodada da catraca em andamento (o cancelado ficava
preso na checagem obrigatória), e a rodada do código segue cancelando a obsoleta. O rótulo continua disparando a catraca."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
YML = (RAIZ / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
ROTULO = ("labeled", "unlabeled")
OUTROS = ("opened", "synchronize", "reopened", "edited")


def concorrencia():
    bloco = re.search(r"(?m)^concurrency:\n  group: (.+)\n  cancel-in-progress: (.+)\n", YML)
    assert bloco, "catraca.yml: sem o bloco concurrency (group e cancel-in-progress)"
    return bloco.group(1), bloco.group(2)


def avaliar(grupo, cancela, acao, run_id):
    """Avalia as duas expressões do bloco para uma ação e um run (só as formas usadas: contains(fromJSON), &&, ||, format)."""
    e_rotulo = acao in ROTULO
    gh = {"github.ref": "refs/pull/7/merge", "github.run_id": str(run_id), "github.event.action": acao}
    saida = grupo
    for k, v in gh.items():
        saida = saida.replace("${{ " + k + " }}", v)
    m = re.search(r"\$\{\{ (.+?) \}\}", saida)
    while m:
        expr = m.group(1)
        if "contains(" in expr and "&&" in expr:
            resto = expr.split("&&", 1)[1]
            sim, _, nao = resto.partition("||")
            val = sim.strip() if e_rotulo else nao.strip()
            val = val.replace("github.run_id", str(run_id)).strip("' ")
            val = re.sub(r"format\('([^']*)', *[^)]*\)", lambda f: f.group(1).replace("{0}", str(run_id)), val).strip("' ")
        else:
            raise AssertionError(f"expressão fora das formas conhecidas: {expr}")
        saida = saida[:m.start()] + val + saida[m.end():]
        m = re.search(r"\$\{\{ (.+?) \}\}", saida)
    c = re.fullmatch(r"\$\{\{ (.+) \}\}", cancela.strip())
    expr = c.group(1).strip() if c else cancela.strip()
    if expr in ("true", "false"):
        return saida, expr == "true"
    assert "contains(" in expr and "fromJSON" in expr, expr
    return saida, (not e_rotulo) if expr.startswith("!") else e_rotulo


class RotuloNaoCancela(unittest.TestCase):
    def test_rotulo_nao_entra_no_grupo_da_rodada_do_codigo(self):
        grupo, cancela = concorrencia()
        codigo, _ = avaliar(grupo, cancela, "synchronize", 1)
        for acao in ROTULO:
            with self.subTest(acao=acao):
                rotulo, _ = avaliar(grupo, cancela, acao, 2)
                self.assertNotEqual(rotulo, codigo, "o rótulo cairia no grupo do código e cancelaria a rodada em andamento")

    def test_rodada_de_rotulo_nunca_e_cancelada_nem_por_outro_rotulo(self):
        grupo, cancela = concorrencia()
        for acao in ROTULO:
            with self.subTest(acao=acao):
                a, cancela_a = avaliar(grupo, cancela, acao, 2)
                b, _ = avaliar(grupo, cancela, "labeled" if acao == "unlabeled" else "unlabeled", 3)
                self.assertFalse(cancela_a)
                self.assertNotEqual(a, b, "dois rótulos seguidos no mesmo grupo: o mais novo substituiria o pendente (cancelado)")

    def test_rodada_do_codigo_segue_cancelando_a_obsoleta(self):
        grupo, cancela = concorrencia()
        for acao in OUTROS:
            with self.subTest(acao=acao):
                g1, c1 = avaliar(grupo, cancela, acao, 10)
                g2, _ = avaliar(grupo, cancela, "synchronize", 11)
                self.assertTrue(c1)
                self.assertEqual(g1, g2, "a rodada nova do código não cai no grupo da anterior")

    def test_grupo_continua_separado_por_pr(self):
        grupo, _ = concorrencia()
        self.assertIn("github.ref", grupo)

    def test_rotulo_continua_disparando_a_catraca(self):
        """Sem o gatilho, o rótulo tirado não reavaliaria o head e valeria o verde velho (a brecha que a espera fecha)."""
        tipos = re.search(r"(?m)^    types: \[(.+)\]", YML)
        self.assertIsNotNone(tipos)
        for t in ROTULO + ("synchronize",):
            self.assertIn(t, [x.strip() for x in tipos.group(1).split(",")])

    def test_agregador_segue_reprovando_cancelado(self):
        self.assertRegex(YML, r"(?m)^    if: always\(\)\s*$")
        self.assertIn('[ "$CONFERENCIA" = success ]', YML)


if __name__ == "__main__":
    unittest.main()
