"""v049 E1.1769 (C2 da sonda 1371): o job `mutantes` do diario.yml é uma matriz de 3 partes da fatia do dia."""
import json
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
        """O que o PR mudou aqui: com a matriz, a parte que falha reprova o seu job sem cancelar as outras (`fail-fast: false`)
        e o job continua sem `continue-on-error`; o exit 1 do passo é o de sempre."""
        job = self.job()
        self.assertIn("    strategy:\n      fail-fast: false\n", job)
        self.assertIn("|| { echo \"mutante vivo ou inválido em: $linha\"; ruim=1; }", job)
        self.assertIn('exit "$ruim"', job)
        self.assertNotIn("continue-on-error", job)

    def programa(self, dia=None):
        py = self.job().split("<<'PY' > \"$RUNNER_TEMP/fatia.txt\"\n", 1)[1].split("\n          PY\n", 1)[0]
        py = "\n".join(linha[10:] for linha in py.splitlines())
        if dia is not None:  # o dia do ano fixo: a fatia deixa de depender da data de hoje
            self.assertIn("datetime.date.today()", py)
            py = py.replace("datetime.date.today()", f"datetime.date.fromordinal(datetime.date(2026, 1, 1).toordinal() + {dia - 1})")
        return py

    def roda(self, parte, dia=None):
        env = {"PATH": os.environ["PATH"]}
        if parte is not None:
            env["PARTE"] = parte
        return subprocess.run([sys.executable, "-I", "-"], input=self.programa(dia), cwd=RAIZ, env=env, capture_output=True,
                              text=True, timeout=60)

    def fatia(self, parte, dia=None):
        r = self.roda(str(parte), dia)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [linha.split()[0] for linha in r.stdout.splitlines()]

    @staticmethod
    def esperada(dia):
        """A fatia do dia sem passar pelo passo: as specs de índice dia % 30 que ainda têm mutante fora dos pendentes."""
        pendentes = set()
        arquivo = RAIZ / "tests" / "fixtures" / "mutantes-pendentes.txt"
        for linha in (arquivo.read_text(encoding="utf-8").splitlines() if arquivo.is_file() else []):
            if linha.strip() and not linha.startswith("#"):
                spec, _, id_ = linha.strip().rpartition(": ")
                pendentes.add((spec, id_))
        specs = sorted((RAIZ / "tests" / "mutantes").glob("*.json"))
        return [s.relative_to(RAIZ).as_posix() for i, s in enumerate(specs) if i % 30 == dia % 30
                and any((s.relative_to(RAIZ).as_posix(), m["id"]) not in pendentes
                        for m in json.loads(s.read_text(encoding="utf-8"))["mutantes"])]

    def test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias(self):
        self.assertIn("if i % 30 != dia % 30:", self.job())
        vistas = 0
        for dia in range(1, 31):
            partes = [self.fatia(n, dia) for n in (1, 2, 3)]
            todas = sum(partes, [])
            self.assertEqual(len(todas), len(set(todas)), (dia, partes))
            self.assertEqual(sorted(todas), sorted(self.esperada(dia)), (dia, partes))  # a união das 3 é a fatia do dia
            vistas += len(todas)
        self.assertGreaterEqual(vistas, 30)

    def test_parte_ausente_ou_fora_de_1_a_3_e_recusada_com_saida_1(self):
        """A sonda do CI 1371: PARTE 4, 0, -1 ou ausente deixava a fatia vazia (ou só a parte 1) e o job verde."""
        for ruim in (None, "", "0", "4", "-1", "1.0", " 1", "um"):
            with self.subTest(parte=ruim):
                r = self.roda(ruim)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertEqual(r.stdout, "")
                self.assertIn("PARTE", r.stderr)
        for boa in ("1", "2", "3"):
            with self.subTest(parte=boa):
                self.assertEqual(self.roda(boa).returncode, 0)


if __name__ == "__main__":
    unittest.main()
