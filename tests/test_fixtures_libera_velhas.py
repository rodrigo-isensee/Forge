"""E14.313 (v048): as fixtures `libera` das branches antigas `melhoria/trava-modelo` e `melhoria/mp1311-conformidade-destino`
(falsos positivos que a trava recusava por engano) contra o hook `conformidade` da develop atual.

Cópias em tests/hooks_velhas/<branch>/conformidade/, rodadas pela mesma máquina do tests/test_hooks.py. A tabela HOJE
fixa o que o hook faz com cada uma: `None` libera (código 0, stderr vazio); um texto barra (código 2, com o texto no
stderr). Quando uma que barra passar a liberar (ou o contrário), o subTest cai e a tabela e o relatório
docs/qa/fixtures-libera-velhas.md se refazem: a branch antiga cujas fixtures todas liberam já pode ser apagada."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import minimo  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import Fixture  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

VELHAS = Path(__file__).resolve().parent / "hooks_velhas"
EM_VIGOR = "R-CONFORMIDADE: arquivo em vigor ("
TMPDIR = "R-CONFORMIDADE: `$TMPDIR` com ação crítica: o hook não modela"
PROVA = "R-VERIFY: a prova da suíte só é gravada pelo pre-push"
HOJE = {  # branch -> fixture (sem .json) -> None (libera) ou o trecho do stderr de quem barra
    "trava-modelo": {
        "trava-modelo-config-write-libera": EM_VIGOR + ".forge/config.json)",
        "trava-modelo-githooks-edit-libera": EM_VIGOR + ".githooks/)",
        "trava-modelo-githooks-novo-libera": EM_VIGOR + ".githooks/)",
        "trava-modelo-githooks-write-libera": EM_VIGOR + ".githooks/)",
        "trava-modelo-pelo-link-do-home-libera": EM_VIGOR + ".githooks/)",
    },
    "mp1311-conformidade-destino": {
        "destino-aceita-commit-com-heredoc-e-push-na-mesma-chamada-libera": None,
        "destino-aceita-heredoc-com-apostrofo-no-commit-libera": None,
        "destino-aceita-laco-do-esperar-estado-com-cache-temporario-libera": None,
        "destino-aceita-mutante-com-sed-libera": None,
        "destino-cita-docs-qa-no-heredoc-gravado-no-tmpdir-libera": TMPDIR,
        "destino-echo-cita-forge-versao-no-tmpdir-libera": TMPDIR,
        "destino-gh-pr-checks-com-tmpdir-e-leitura-de-docs-qa-libera": TMPDIR,
        "destino-grep-le-claude-md-para-o-tmpdir-libera": "R-CONFORMIDADE: `${` com ação crítica: o hook não modela",
        "destino-prova-laco-de-leitura-em-caminho-absoluto-libera": PROVA,
        "destino-rverify-leitura-que-cita-a-prova-libera": PROVA,
    },
}


class LiberaVelhas(unittest.TestCase):
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def hoje(self, branch):
        tabela = HOJE[branch]
        fixtures = minimo([Fixture(p) for p in sorted((VELHAS / branch / "conformidade").glob("*-libera.json"))],
                          len(tabela), branch)
        self.assertEqual([f.caminho.stem for f in fixtures], sorted(tabela), "a tabela HOJE cobre cada fixture")
        for f in fixtures:
            self.assertEqual(f.dados["esperado"]["codigo"], 0, "a fixture libera da branch antiga espera código 0")
            if tabela[f.caminho.stem] is not None:  # o que o hook da develop faz hoje: barra, com este texto
                f.dados["esperado"] = {"codigo": 2, "stderr": tabela[f.caminho.stem]}
        casos = [(f"{branch}/{f.caminho.stem}", f) for f in fixtures]
        self.assertEqual(self.executar_em_lote(casos), len(fixtures), "toda fixture é verificada")

    def test_trava_modelo_hoje_barra_todas(self):
        self.hoje("trava-modelo")

    def test_mp1311_conformidade_destino_hoje_libera_4_e_barra_6(self):
        self.hoje("mp1311-conformidade-destino")


if __name__ == "__main__":
    unittest.main()
