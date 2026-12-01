"""E14.313 e E14.800 (v048): as fixtures `libera` da branch antiga `melhoria/mp1311-conformidade-destino` que são caso
legítimo (o laço da skill esperar-estado, o mutante com sed, o commit em heredoc com apóstrofo e com push) contra o hook
`conformidade` da develop: cada uma libera (código 0, stderr vazio). As obsoletas foram apagadas; a decisão por fixture
está em docs/engineering/v048-fixtures-libera-velhas.md. Cópias em tests/hooks_velhas/<branch>/conformidade/, rodadas pela mesma
máquina do tests/test_hooks.py."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import minimo  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import Fixture  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

VELHAS = Path(__file__).resolve().parent / "hooks_velhas"
LEGITIMAS = {  # branch -> fixtures (sem .json) que liberam na develop e não podem voltar a barrar
    "mp1311-conformidade-destino": [
        "destino-aceita-commit-com-heredoc-e-push-na-mesma-chamada-libera",
        "destino-aceita-heredoc-com-apostrofo-no-commit-libera",
        "destino-aceita-laco-do-esperar-estado-com-cache-temporario-libera",
        "destino-aceita-mutante-com-sed-libera",
    ],
}


class LiberaVelhas(unittest.TestCase):
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def test_mp1311_conformidade_destino_libera_as_legitimas(self):
        branch = "mp1311-conformidade-destino"
        nomes = LEGITIMAS[branch]
        fixtures = minimo([Fixture(p) for p in sorted((VELHAS / branch / "conformidade").glob("*-libera.json"))],
                          len(nomes), branch)
        self.assertEqual([f.caminho.stem for f in fixtures], nomes, "só as legítimas ficam na pasta")
        for f in fixtures:
            self.assertEqual(f.dados["esperado"], {"codigo": 0}, "a fixture legítima espera liberar")
        casos = [(f"{branch}/{f.caminho.stem}", f) for f in fixtures]
        self.assertEqual(self.executar_em_lote(casos), len(fixtures), "toda fixture é verificada")


if __name__ == "__main__":
    unittest.main()
