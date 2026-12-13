"""v049 E1.1769 (C2 da sonda 1371): o job `mutantes` do diario.yml é uma matriz de 3 partes da fatia do dia."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


DIARIO = (RAIZ / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")


class DiarioMutantesEmTresPartes(unittest.TestCase):
    """v049 E1.1769 (C2 da sonda 1371): o job `mutantes` do diario.yml é uma matriz de 3 partes da fatia do dia (cada uma dentro dos
    60 min), mantém o exit 1 com mutante vivo e o ciclo de 30 dias. O Python do passo é extraído e executado de verdade."""

    def job(self):
        return DIARIO.split("\n  mutantes:\n", 1)[1].split("\n  cartao:\n", 1)[0]

    def test_matriz_de_tres_partes_dentro_do_timeout(self):
        job = self.job()
        self.assertIn("      matrix:\n        parte: [1, 2, 3]\n", job)
        self.assertIn("parte ${{ matrix.parte }}/3", job)
        self.assertIn("timeout-minutes: 60", job)
        self.assertIn("PARTE: ${{ matrix.parte }}", job)

    def test_exit_um_com_mutante_vivo(self):
        job = self.job()
        self.assertIn("|| { echo \"mutante vivo ou inválido em: $linha\"; ruim=1; }", job)
        self.assertIn('exit "$ruim"', job)
        self.assertNotIn("continue-on-error", job)

    def fatia(self, parte):
        py = self.job().split("<<'PY' > \"$RUNNER_TEMP/fatia.txt\"\n", 1)[1].split("\n          PY\n", 1)[0]
        py = "\n".join(linha[10:] for linha in py.splitlines())
        env = {"PARTE": str(parte), "PATH": os.environ["PATH"]}
        r = subprocess.run([sys.executable, "-I", "-"], input=py, cwd=RAIZ, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [linha.split()[0] for linha in r.stdout.splitlines()]

    def test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias(self):
        partes = [self.fatia(n) for n in (1, 2, 3)]
        todas = sum(partes, [])
        self.assertEqual(len(todas), len(set(todas)), partes)
        self.assertGreaterEqual(len(partes[0]), 1)
        self.assertIn("if i % 30 != dia % 30:", self.job())


if __name__ == "__main__":
    unittest.main()
