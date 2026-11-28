"""FECHAR-USA-FORGE-CHECK-DA-ARVORE (v048 E14.105): fora do modo de teste, o `forge-fechar` usa o `forge-check` ao lado dele (a mesma
árvore) quando existe e é executável; só sem ele, o do PATH (o do plugin instalado, outra versão). A linha `forge-check usado:` do log diz
qual foi. O modo de teste (FORGE_FECHAR_TESTE=1, FORGE_CHECK) não muda.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` falso) sem herdar os testes dele.
"""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

FALSO = '#!/usr/bin/env bash\necho "{marca} $*" >> "$REGISTRO"\nexit 1\n'


class CheckDaArvore(unittest.TestCase):
    git, chamadas, tearDown = base.Fechar.git, base.Fechar.chamadas, base.Fechar.tearDown

    def setUp(self):
        base.Fechar.setUp(self)
        self.fab = self.tmp / "fab" / "bin"
        self.fab.mkdir(parents=True)
        shutil.copy(base.SCRIPT, self.fab / "forge-fechar")
        self.caminho = self.tmp / "caminho"
        self.caminho.mkdir()
        self.falso(self.caminho / "forge-check", "do-path")
        (self.caminho / "gh").symlink_to(self.tmp / "gh")
        # FECHAR-NUNCA-AUTO: fora do modo de teste a cópia tem de ser a da origin/develop
        (self.proj / "bin").mkdir()
        shutil.copy(base.SCRIPT, self.proj / "bin" / "forge-fechar")
        self.git("add", "bin/forge-fechar")
        self.git("commit", "-q", "-m", "chore: fechar")
        self.git("push", "-q", "origin", "develop")

    def falso(self, caminho, marca, executavel=True):
        caminho.write_text(FALSO.format(marca=marca), encoding="utf-8")
        caminho.chmod(0o755 if executavel else 0o644)

    def rodar(self, teste=False):
        fora = ("FORGE_CHECK", "FORGE_GH", "FORGE_PROMOVER", "FORGE_FECHAR_INTERVALO", "FORGE_FECHAR_PAUSA")
        env = {k: v for k, v in self.env.items() if k not in fora + (() if teste else ("FORGE_FECHAR_TESTE",))}
        env["PATH"] = f"{self.caminho}:{env['PATH']}"
        if teste:
            env.update(FORGE_CHECK=str(self.tmp / "check"), FORGE_GH=str(self.tmp / "gh"))
        r = subprocess.run(["bash", str(self.fab / "forge-fechar"), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env,
                           capture_output=True, text=True, timeout=60)
        logs = list((self.tmp / "logs").glob("forge-fechar-*.log"))
        self.assertEqual(len(logs), 1, r.stdout + r.stderr)
        return r, logs[0].read_text(encoding="utf-8")

    def marcas(self):
        return [c.split()[0] for c in self.chamadas() if c.split()[0] != "gh" and c.split()[1:2] == ["pr"]]

    def test_com_o_forge_check_ao_lado_usa_o_dele_e_nao_o_do_path(self):
        self.falso(self.fab / "forge-check", "ao-lado")
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["ao-lado"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.fab.resolve() / 'forge-check'}\n", log)

    def test_ao_lado_sem_permissao_de_execucao_usa_o_do_path(self):
        self.falso(self.fab / "forge-check", "ao-lado", executavel=False)
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_ao_lado_que_e_pasta_usa_o_do_path(self):
        (self.fab / "forge-check").mkdir()
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_sem_o_forge_check_ao_lado_usa_o_do_path(self):
        r, log = self.rodar()
        self.assertIn("parou no passo 1", r.stderr)
        self.assertEqual(self.marcas(), ["do-path"], self.chamadas())
        self.assertIn(f"forge-check usado: {self.caminho / 'forge-check'}\n", log)

    def test_modo_de_teste_segue_o_forge_check_da_variavel(self):
        self.falso(self.fab / "forge-check", "ao-lado")
        _, log = self.rodar(teste=True)
        self.assertEqual(set(self.marcas()), {"forge-check"}, self.chamadas())  # o CHECK_FALSO do test_fechar anota `forge-check pr ...`
        self.assertIn(f"forge-check usado: {self.tmp / 'check'}\n", log)


if __name__ == "__main__":
    unittest.main()
