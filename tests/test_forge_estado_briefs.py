"""B1 do desenho de vagas cheias (v049 E1.1508): a lista em disco `briefs-prontos.json` (bin/forge_estado.py), sem rede,
que o hook `vigia` vai ler para avisar "brief pronto" quando houver vaga. Os briefs selados dos pedidos abertos, sem os
disparados e sem os de entrega conferida da etapa depois do selo, na ordem do selo; gravada como a `prs-abertos.json`."""
import json
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bin"))
sys.path.insert(0, str(RAIZ / "hooks"))
import agentes  # noqa: E402
import forge_estado as E  # noqa: E402

fc = carregar("forge_check_briefs_prontos", RAIZ / "bin" / "forge-check")

A, B, C = ("a" * 64), ("b" * 64), ("c" * 64)
SHA40 = "d" * 40


def selo(nome, sha, quando="2026-12-10 20:17"):
    return f"- {quando}: brief selado docs/briefs/{nome} {sha}"


def conferida(sha40=SHA40, quando="2026-12-10 21:00"):
    return f"- {quando}: entrega conferida {sha40}"


def nunca(_caminho, _sha256, _conferida):
    return False


def prontos(*historicos, disparados=()):
    return E.briefs_prontos(historicos, list(disparados), fc.NOME_SEGURO_DE_BRIEF)


class BriefsProntos(unittest.TestCase):
    def test_1_selo_de_pedido_aberto_vira_item(self):
        self.assertEqual(prontos(([selo("v049-tech-lead-1.md", A)], nunca)),
                         [{"caminho": "docs/briefs/v049-tech-lead-1.md", "sha256": A}])

    def test_2_entrega_conferida_da_etapa_depois_do_selo_tira_o_item(self):
        def entregue(caminho, sha256, sha40):
            return (caminho, sha256, sha40) == ("docs/briefs/v049-tech-lead-1.md", A, SHA40)

        linhas = [selo("v049-tech-lead-1.md", A), selo("v049-qa-engineer-2.md", B), conferida()]
        self.assertEqual(prontos((linhas, entregue)), [{"caminho": "docs/briefs/v049-qa-engineer-2.md", "sha256": B}])

    def test_2_conferida_antes_do_selo_nao_tira_o_item(self):
        linhas = [conferida(quando="2026-12-10 19:00"), selo("v049-tech-lead-1.md", A)]
        self.assertEqual(len(prontos((linhas, lambda *_: True))), 1)

    def test_3_brief_disparado_sai(self):
        linhas = [selo("v049-tech-lead-1.md", A), selo("v049-qa-engineer-2.md", B)]
        disparados = [{"caminho": "docs/briefs/v049-tech-lead-1.md", "sha256": A}, "lixo",
                      {"caminho": "docs/briefs/v049-qa-engineer-2.md", "sha256": C}]
        self.assertEqual(prontos((linhas, nunca), disparados=disparados),
                         [{"caminho": "docs/briefs/v049-qa-engineer-2.md", "sha256": B}])

    def test_4_nome_fora_da_forma_segura_fica_fora(self):
        linhas = [selo("../x.md", A), selo("-x.md", A), selo("a/b.md", A), selo("ok.md", B)]
        self.assertEqual(prontos((linhas, nunca)), [{"caminho": "docs/briefs/ok.md", "sha256": B}])

    def test_4_ar14_selo_lido_igual_ao_brief_selado_do_forge_check(self):
        linhas = [selo("v049-a.md", A), selo("../x.md", A), selo("-x.md", A), selo("a/b.md", A), selo("x y.md", A),
                  selo("x.md", "A" * 64), selo("x.md", A[:63]), selo("x.md", A) + "  ", selo("x.md", A) + " z",
                  "  " + selo("x.md", A), selo("x.md", A, quando="2026-12-10 9:00"), selo("x.txt", A)]
        for linha in linhas:
            with self.subTest(linha=linha):
                m = fc.BRIEF_SELADO.match(linha)
                esperado = [{"caminho": m.group(1), "sha256": m.group(2)}] if m else []
                self.assertEqual(prontos(([linha], nunca)), esperado)

    def test_ar14_conferida_lida_igual_a_do_forge_check(self):
        linhas = [conferida(), conferida()[:-1], conferida() + " resto", conferida("D" * 40), "x" + conferida(),
                  conferida(quando="2026-12-10 9:00")]
        for linha in linhas:
            with self.subTest(linha=linha):
                visto = []
                prontos(([selo("x.md", A, quando="2026-12-10 08:00"), linha], lambda *a: visto.append(a[2])))
                m = fc.ENTREGA_CONFERIDA.match(linha)
                self.assertEqual(visto, [m.group(1)] if m else [])

    def test_5_ordem_do_selo_entre_pedidos(self):
        p1 = ([selo("p1-a.md", A, "2026-12-10 10:00"), selo("p1-b.md", B, "2026-12-10 12:00")], nunca)
        p2 = ([selo("p2-c.md", C, "2026-12-10 11:00")], nunca)
        self.assertEqual([b["caminho"] for b in prontos(p1, p2)],
                         ["docs/briefs/p1-a.md", "docs/briefs/p2-c.md", "docs/briefs/p1-b.md"])

    def test_5_selado_de_novo_vale_o_ultimo_selo(self):
        linhas = [selo("x.md", A, "2026-12-10 10:00"), selo("y.md", B, "2026-12-10 11:00"), selo("x.md", C, "2026-12-10 12:00")]
        self.assertEqual(prontos((linhas, nunca)),
                         [{"caminho": "docs/briefs/y.md", "sha256": B}, {"caminho": "docs/briefs/x.md", "sha256": C}])


class GravarBriefsProntos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)
        self.lista = self.pasta / E.NOME_DOS_BRIEFS

    def test_6_grava_atomica_0600_com_versao_gravado_em_e_teto_de_64(self):
        briefs = [{"caminho": f"docs/briefs/b{i}.md", "sha256": A} for i in range(70)]
        E.gravar_briefs_prontos(self.lista, briefs, 1_800_000_000.9)
        dados = json.loads(self.lista.read_text(encoding="utf-8"))
        self.assertEqual((dados["versao"], dados["gravado_em"]), (1, 1_800_000_000))
        self.assertEqual(dados["briefs"], briefs[:64])
        self.assertEqual(stat.S_IMODE(self.lista.stat().st_mode), 0o600)
        self.assertEqual(sorted(p.name for p in self.pasta.iterdir()), [E.NOME_DOS_BRIEFS])

    def test_6_grava_pelo_gravar_privado(self):
        with mock.patch.object(E, "gravar_privado") as gravar:
            E.gravar_briefs_prontos(self.lista, [], 5)
        gravar.assert_called_once_with(self.lista, {"versao": 1, "gravado_em": 5, "briefs": []})

    def test_6_sem_a_pasta_de_estado_nao_grava_nada(self):
        with mock.patch.object(E, "gravar_privado") as gravar:
            E.gravar_briefs_prontos(self.pasta / "nao-existe" / E.NOME_DOS_BRIEFS, [], 1)
            E.gravar_briefs_prontos(None, [], 1)
        gravar.assert_not_called()
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_nome_ao_lado_do_agentes_json(self):
        with mock.patch.object(agentes, "arquivo_de_estado", lambda _r: self.pasta / "run" / "agentes.json"):
            self.assertEqual(E.lista_de_briefs(self.pasta), self.pasta / "run" / "briefs-prontos.json")
        with mock.patch.object(agentes, "arquivo_de_estado", lambda _r: None):
            self.assertIsNone(E.lista_de_briefs(self.pasta))


if __name__ == "__main__":
    unittest.main()
