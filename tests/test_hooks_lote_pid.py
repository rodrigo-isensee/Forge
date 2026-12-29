"""LOTE-FIXTURES-PID (v052 E900.612): só as fixtures dos hooks que dependem de PID, do namespace ou da trava do `pesado`.

Roda a mesma máquina do `tests/test_hooks.py`; existe à parte para os mutantes de `hooks/agentes.py` e `hooks/pesado.py`
rodarem sem as quatro fatias, e porque o `test_hooks` já está no limite de peso (`tests/test_pesos_teto.py`)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402  (o módulo, não a classe Hooks: importada, o unittest a rodaria aqui também)
from test_hooks import FIXTURES, Fixture  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class LoteDePidEDoPesado(unittest.TestCase):
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def test_fixtures_de_pid_e_do_pesado(self):
        fixtures = [Fixture(p) for p in sorted(FIXTURES.glob("*/*.json"))]
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in fixtures
                if self.depende_de_pid_ou_trava(f) and f.dados.get("prazo_de_producao") is not True]
        por_hook = {hook: sum(f.hook == hook for _, f in lote) for hook in ("agentes", "pesado")}
        self.assertGreaterEqual(por_hook["agentes"], 18, "as fixtures de PID do `agentes`")
        self.assertGreaterEqual(por_hook["pesado"], 26, "as fixtures do `pesado`")
        self.assertEqual(self.executar_em_lote(lote), len(lote))


if __name__ == "__main__":
    unittest.main()
