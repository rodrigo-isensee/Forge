"""PREVIO-LENTO (v049 E1.4133): a conferência do head não compara, uma a uma, as entregas conferidas que já estão na base quando o diff
da branch as recusa todas. Conta as chamadas ao git, nunca segundos, e confere cada veredito com o do caminho inteiro."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import git  # noqa: E402
from test_volta_por_delta import Repositorio, carregar_forge_check  # noqa: E402

fc = carregar_forge_check()
MANIFESTO = ".claude-plugin/plugin.json"


class ConferidasNaBase(Repositorio):
    def setUp(self):
        super().setUp()
        git("switch", "-q", "develop", cwd=self.repo)
        self.na_base = [self.commitar({"src/app.txt": f"v{n}\n", "CHANGELOG.md": f"{n}\n", "agents/a.md": f"{n}\n",
                                       MANIFESTO: json.dumps({"name": "x", "version": f"0.0.{n}"})}, f"item {n}") for n in range(2, 10)]
        git("switch", "-q", "-C", "melhoria/x", "develop", cwd=self.repo)

    def linhas(self, conferidas, base="develop", inteiro=False):
        """(violações, chamadas ao git) da conferência; `inteiro`: sem o filtro, o caminho que compara todas."""
        texto = "# p1\n\n## Histórico\n" + "".join(f"- 2026-12-27 10:00: entrega conferida {c}\n" for c in conferidas)
        filtro = (lambda raiz, todas, *_: todas) if inteiro else fc.conferidas_a_comparar
        with mock.patch.object(fc, "pedido_da_conferencia", return_value=(Path("docs/pedidos/p1.md"), texto, None)), \
                mock.patch.object(fc, "conferidas_a_comparar", filtro), mock.patch.object(fc, "git", wraps=fc.git) as chamadas:
            return fc.linhas_da_conferencia(self.repo, "p1", None, base, "melhoria/x"), chamadas.call_count

    def test_o_numero_de_chamadas_ao_git_nao_cresce_com_as_conferidas_da_base(self):
        self.commitar({"src/novo.py": "x = 1\n"}, "código da branch")
        poucas, muitas = self.linhas(self.na_base[:1]), self.linhas(self.na_base)
        self.assertIn("nenhuma linha", poucas[0][0])
        self.assertEqual(poucas, muitas)
        self.assertGreater(self.linhas(self.na_base, inteiro=True)[1], muitas[1] + 5 * len(self.na_base))

    def test_o_veredito_e_o_do_caminho_inteiro(self):
        manifesto = json.dumps({"name": "x", "version": "0.1.0"})
        casos = {"código": ({"src/novo.py": "x\n"}, 1), "agente em .md": ({"agents/a.md": "outro\n"}, 1),
                 "código desfeito para o da conferida": ({"src/app.txt": "v2\n"}, 1), "só texto": ({"CHANGELOG.md": "outro\n"}, 0),
                 "parecer e anexo": ({"docs/reviews/p1.md": "x\n", "docs/qa/p1.json": "{}\n"}, 0), "só a versão": ({MANIFESTO: manifesto}, 0),
                 "regra": ({"docs/regras/R-X.md": "x\n"}, 1), "modelo": ({"docs/_m.md": "x\n"}, 1),
                 "aceite de outro pedido": ({"docs/security/aceites/z.md": "x\n"}, 1)}
        for nome, (arquivos, recusas) in casos.items():
            with self.subTest(nome):
                git("reset", "-q", "--hard", "develop", cwd=self.repo)
                self.commitar(arquivos, nome)
                novo = self.linhas(self.na_base)[0]
                self.assertEqual(len(novo), recusas, novo)
                self.assertEqual(novo, self.linhas(self.na_base, inteiro=True)[0])

    def test_a_conferida_da_propria_branch_segue_comparada(self):
        propria = self.commitar({"src/novo.py": "x = 1\n"}, "código da branch")
        self.commitar({"docs/reviews/p1.md": "x\n"}, "parecer")
        self.assertEqual(self.linhas([propria, *self.na_base])[0], [])
        self.commitar({"src/novo.py": "x = 2\n"}, "volta")
        self.assertIn("nenhuma linha", self.linhas([propria, *self.na_base])[0][0])

    def test_o_nome_que_nunca_e_leve(self):
        for nome in ("bin/x", "docs/x.py", "agents/a.md", "tests/a.txt", "docs/regras/R-X.md", "docs/_m.md", "docs/qa/p.json"):
            with self.subTest(nome):
                self.assertTrue(fc.codigo_pelo_nome(nome))
        for nome in (MANIFESTO, "CHANGELOG.md", "docs/x.md", "docs/x.txt", "changelog.d/x.md"):
            with self.subTest(nome):
                self.assertFalse(fc.codigo_pelo_nome(nome))
        with mock.patch.object(fc, "TEXTO", ("agents/",)):  # a lista branca de texto vale antes da pasta de código
            self.assertFalse(fc.codigo_pelo_nome("agents/a.md"))

    def test_sem_head_sem_base_ou_com_o_git_que_falha_ficam_todas(self):
        head = self.commitar({"src/novo.py": "x = 1\n"}, "código da branch")
        real = fc.git
        self.assertEqual(fc.conferidas_a_comparar(self.repo, self.na_base, head, "develop", fc.LIVRES), [])
        for h, b in ((None, "develop"), (head, None), (head, "nao-existe")):
            with self.subTest(head=h, base=b):
                with mock.patch.object(fc, "git", wraps=real) as chamadas:
                    self.assertEqual(fc.conferidas_a_comparar(self.repo, self.na_base, h, b, fc.LIVRES), self.na_base)
                self.assertEqual(chamadas.call_count, 1 if h and b else 0)
        for comando in ("merge-base", "diff", "rev-list"):
            def falha(raiz, *args, bruto=False, **k):
                if args[0] == comando:
                    return 128, (b"src/x.py\0" if bruto else self.na_base[0] if comando == "merge-base" else "\n".join(self.na_base))
                return real(raiz, *args, bruto=bruto, **k)
            with self.subTest(comando), mock.patch.object(fc, "git", falha):
                self.assertEqual(fc.conferidas_a_comparar(self.repo, self.na_base, head, "develop", fc.LIVRES), self.na_base)


if __name__ == "__main__":
    unittest.main()
