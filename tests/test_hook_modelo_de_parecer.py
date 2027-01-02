"""v052 E900.1884: o hook `conformidade` não confunde o modelo de parecer de `templates/projeto` com um parecer, na escrita
por comando; todo outro caminho segue recusado. De ponta a ponta: o hook de verdade num subprocesso, num repositório
temporário, sem rodar o comando."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_conformidade_pareceres as base  # noqa: E402  (o módulo: a classe importada rodaria aqui de novo)

COBRE = ("hooks/conformidade.py",)
MODELO, PARECER = "templates/projeto/docs/reviews/_modelo.md", "docs/reviews/v1.md"


class ModeloDeParecer(base.NoTerminal):

    def setUp(self):
        super().setUp()
        for caminho in (MODELO, PARECER):
            (self.repo / caminho).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / caminho).write_text("x\n", encoding="utf-8")

    def recusa(self, *comandos):
        for comando in comandos:
            with self.subTest(comando=comando):
                r = self.bash(comando)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertRegex(r.stderr, r"^R-REVIEW: parecer \S+ gravado pelo Bash")

    def edita(self, *caminhos):
        return [f"sed -i s/a/b/ {c}" for c in caminhos]

    def test_modelo_das_quatro_pastas_passa(self):
        self.libera(self.edita(*(f"templates/projeto/docs/{p}/_modelo.md" for p in ("reviews", "qa", "security", "devops"))))
        self.libera([f"echo x >> {MODELO}", f"echo x >> {self.repo}/{MODELO}",
                     "cd templates/projeto && sed -i s/a/b/ docs/reviews/_modelo.md"])

    def test_parecer_e_nome_igual_fora_do_modelo_recusam(self):
        self.recusa(*self.edita(PARECER, "docs/reviews/_modelo.md", "outra/pasta/docs/reviews/_modelo.md",
                                "outra/templates/projeto/docs/reviews/_modelo.md"))

    def test_outro_arquivo_na_pasta_do_modelo_recusa(self):
        self.recusa(*self.edita("templates/projeto/docs/reviews/v1.md", "templates/projeto/docs/reviews/a/_modelo.md",
                                "templates/projeto/docs/ux/_modelo.md", "templates/projeto/docs/reviews/*.md"))

    def test_subida_de_pasta_recusa(self):
        self.recusa(*self.edita(f"templates/projeto/../../{PARECER}", "templates/projeto/../../docs/reviews/_modelo.md"))

    def test_maiuscula_recusa(self):
        self.recusa(*self.edita("templates/projeto/docs/reviews/_MODELO.md", "Templates/Projeto/docs/reviews/_modelo.md"))

    def test_link_no_lugar_do_modelo_recusa(self):
        """O nome é o do modelo e o arquivo real é o parecer: o link no arquivo e o link na pasta."""
        (self.repo / MODELO).unlink()
        (self.repo / MODELO).symlink_to(self.repo / PARECER)
        (self.repo / "templates/projeto/docs/qa").symlink_to(self.repo / "docs/reviews")
        self.recusa(*self.edita(MODELO, "templates/projeto/docs/qa/_modelo.md"))

    def test_modelo_e_parecer_na_mesma_linha_recusam(self):
        self.recusa(*self.edita(f"{MODELO} {PARECER}", f"{PARECER} {MODELO}"), f"cp {MODELO} {PARECER}", f"mv {PARECER} {MODELO}")


if __name__ == "__main__":
    unittest.main()
