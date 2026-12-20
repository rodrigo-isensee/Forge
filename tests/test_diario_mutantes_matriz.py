"""v049 E1.1769 (C2 da sonda 1371): o job `mutantes` do diario.yml é uma matriz de partes da fatia do dia (v049 E1.2846: 4 partes equilibradas por peso)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


DIARIO = (RAIZ / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")


class DiarioMutantesEmTresPartes(unittest.TestCase):  # o nome fica (R-CONFORMIDADE); a matriz hoje tem 4 partes
    """v049 E1.1769 (C2 da sonda 1371): o job `mutantes` do diario.yml é uma matriz de 3 partes da fatia do dia (cada uma dentro dos
    60 min), mantém o exit 1 com mutante vivo e o ciclo de 30 dias. O Python do passo é extraído e executado de verdade."""

    def job(self):
        return DIARIO.split("\n  mutantes:\n", 1)[1].split("\n  cartao:\n", 1)[0]

    def test_matriz_de_tres_partes_dentro_do_timeout(self):
        job = self.job()
        self.assertIn("      matrix:\n        parte: [1, 2, 3, 4]\n", job)
        self.assertIn("parte ${{ matrix.parte }}/4", job)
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

    def roda(self, parte, dia=None, cwd=RAIZ):
        env = {"PATH": os.environ["PATH"]}
        if parte is not None:
            env["PARTE"] = parte
        return subprocess.run([sys.executable, "-I", "-"], input=self.programa(dia), cwd=cwd, env=env, capture_output=True,
                              text=True, timeout=60)

    def fatia(self, parte, dia, cwd):
        r = self.roda(str(parte), dia, cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [linha.split()[0] for linha in r.stdout.splitlines()]

    N_SPECS = 95  # 3 a 4 specs por dia do ciclo: as 3 partes têm o que repartir

    def arvore(self, tmp):
        """Árvore descartável (o teste não varre o tests/mutantes real): N_SPECS specs e uma delas toda pendente."""
        (tmp / "tests" / "mutantes").mkdir(parents=True)
        (tmp / "tests" / "fixtures").mkdir()
        for n in range(self.N_SPECS):
            (tmp / "tests" / "mutantes" / f"s{n:03d}.json").write_text(json.dumps(
                {"pedido": "x", "mutantes": [{"id": "M1"}, {"id": "M2"}]}), encoding="utf-8")
        (tmp / "tests" / "fixtures" / "mutantes-pendentes.txt").write_text(
            "# nota\ntests/mutantes/s007.json: M1\ntests/mutantes/s007.json: M2\ntests/mutantes/s008.json: M1\n", encoding="utf-8")

    def esperada(self, dia):
        """A fatia do dia sem passar pelo passo: as specs de índice dia % 30 com mutante fora dos pendentes (s007 toda pendente)."""
        return [f"tests/mutantes/s{i:03d}.json" for i in range(self.N_SPECS) if i % 30 == dia % 30 and i != 7]

    def test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias(self):
        self.assertIn("if i % 30 != dia % 30:", self.job())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            self.arvore(tmp)
            for dia in range(1, 31):
                partes = [self.fatia(n, dia, tmp) for n in (1, 2, 3, 4)]
                todas = sum(partes, [])
                self.assertEqual(len(todas), len(set(todas)), (dia, partes))
                self.assertEqual(sorted(todas), self.esperada(dia), (dia, partes))  # a união das 4 é a fatia do dia
            # dia 6 do ciclo: as specs 6, 36 e 66, de pesos iguais: uma por parte, a quarta fica vazia
            partes = [self.fatia(n, 6, tmp) for n in (1, 2, 3, 4)]
            self.assertEqual(sorted(len(x) for x in partes), [0, 1, 1, 1], partes)

    def test_pesos_desiguais_nao_juntam_as_specs_pesadas_numa_parte(self):
        """v049 E1.2846: a divisão por índice deixava as specs pesadas juntas (a parte 3 estourava os 60 min); por peso, 8 specs de
        40, 20, 20, 20, 10, 10, 10 e 10 mutantes ficam em cargas 40, 40, 30 e 30 (a maior possível é 40)."""
        pesos = [40, 20, 20, 20, 10, 10, 10, 10]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "tests" / "mutantes").mkdir(parents=True)
            for n in range(30 * len(pesos)):  # a fatia do dia 1 são os índices 1, 31, 61...: ali ficam as specs com peso
                peso = pesos[n // 30] if n % 30 == 1 else 1
                (tmp / "tests" / "mutantes" / f"s{n:03d}.json").write_text(json.dumps(
                    {"pedido": "x", "mutantes": [{"id": f"M{k}"} for k in range(peso)]}), encoding="utf-8")
            partes = [self.fatia(n, 1, tmp) for n in (1, 2, 3, 4)]
            self.assertEqual(len(sum(partes, [])), len(pesos), partes)
            cargas = sorted(sum(pesos[int(s[-8:-5]) // 30] for s in parte) for parte in partes)
            self.assertEqual(cargas, [30, 30, 40, 40], partes)

    def test_parte_ausente_ou_fora_de_1_a_4_e_recusada_com_saida_1(self):
        """A sonda do CI 1371: PARTE 5, 0, -1 ou ausente deixava a fatia vazia (ou só a parte 1) e o job verde."""
        for ruim in (None, "", "0", "5", "-1", "1.0", " 1", "um"):
            with self.subTest(parte=ruim):
                r = self.roda(ruim)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertEqual(r.stdout, "")
                self.assertIn("PARTE", r.stderr)
        for boa in ("1", "2", "3", "4"):
            with self.subTest(parte=boa):
                self.assertEqual(self.roda(boa).returncode, 0)  # na árvore real, só a PARTE importa aqui


if __name__ == "__main__":
    unittest.main()
