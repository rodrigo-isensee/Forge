"""BP15 P1 (v048 E14.1097): o modelo de projeto traz os passos de rollback no formato do pós-release, rodados pelo
mesmo scripts/pos-release (sem script novo). O modelo é recusado do jeito que está; o exemplo dele, preenchido, roda
em ensaio num alvo descartável; o modo real com alvo de ensaio recusa; as skills apontam para o arquivo de passos."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "templates/projeto/scripts/pos-release"
PASSOS = RAIZ / "templates/projeto/docs/devops/rollback.passos"
EXPLICACAO = RAIZ / "templates/projeto/docs/devops/rollback.md"
SKILL_CI = RAIZ / "skills/ci-cd/SKILL.md"
SKILL_OBS = RAIZ / "skills/observabilidade-incidentes/SKILL.md"
EXEMPLO = re.compile(r"^#   ([a-z-]+: .+)$")


class ModeloRollback(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.pasta = Path(t.name)
        (self.pasta / "scripts").mkdir()
        shutil.copy(SCRIPT, self.pasta / "scripts/pos-release")
        self.marca = self.pasta / "marca"

    def exemplo(self):
        """As linhas do exemplo comentado do modelo, sem o comentário."""
        return [m.group(1) for l in PASSOS.read_text(encoding="utf-8").splitlines() if (m := EXEMPLO.match(l))]

    def valor(self, chave):
        return next(l.split(": ", 1)[1] for l in self.exemplo() if l.startswith(chave + ": "))

    def preencher(self):
        """Cópia do modelo com o exemplo descomentado; cada comando vira um script falso que anota o próprio nome."""
        for linha in self.exemplo():
            if linha.startswith("passo: "):
                cmd = self.pasta / linha.split(" :: ", 1)[1]
                cmd.write_text(f'#!/usr/bin/env bash\necho "$(basename "$0")" >> {self.marca}\n', encoding="utf-8")
                cmd.chmod(0o755)
        arq = self.pasta / "rollback.passos"
        arq.write_text("\n".join(self.exemplo()) + "\n", encoding="utf-8")
        return arq

    def rodar(self, modo, arquivo, alvo):
        env = {"PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8", self.valor("alvo-variavel"): alvo}
        return subprocess.run(["bash", str(self.pasta / "scripts/pos-release"), modo, str(arquivo)],
                              env=env, capture_output=True, text=True, timeout=60)

    def descartavel(self):
        return self.valor("ensaio-aceita").replace("*", "1")

    def test_modelo_do_jeito_que_esta_e_recusado_sem_rodar_nada(self):
        r = self.rodar("ensaio", PASSOS, self.descartavel())
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nenhum comando rodou", r.stderr)

    def test_exemplo_preenchido_roda_em_ensaio_os_cinco_passos_na_ordem(self):
        r = self.rodar("ensaio", self.preencher(), self.descartavel())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout.splitlines()[-1], r"^pos-release: OK · 5 de 5 passos · modo ensaio ")
        feitos = self.marca.read_text(encoding="utf-8").split()
        self.assertEqual(feitos, ["tag-anterior.sh", "reimplantar.sh", "saude.sh", "smoke.sh", "registrar-versao.sh"])

    def test_real_com_alvo_de_ensaio_recusa_sem_rodar_nada(self):
        r = self.rodar("real", self.preencher(), self.descartavel())
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("não casa com real-aceita", r.stderr)
        self.assertFalse(self.marca.exists())

    def test_explicacao_e_skills_apontam_para_os_passos(self):
        texto = EXPLICACAO.read_text(encoding="utf-8")
        self.assertIn("scripts/pos-release ensaio docs/devops/rollback.passos", texto)
        self.assertIn("scripts/pos-release real docs/devops/rollback.passos", texto)
        for skill in (SKILL_CI, SKILL_OBS):
            self.assertIn("`rollback.passos`", skill.read_text(encoding="utf-8"), skill)


if __name__ == "__main__":
    unittest.main()
