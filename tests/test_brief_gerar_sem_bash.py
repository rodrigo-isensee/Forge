"""BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH (v049 E1.3096): o `brief gerar` a um destino cujo `tools:` não tem `Bash`
(software-architect, ux-designer) só leva a prova de leitura de arquivo, nunca PQ-N (cmd), (push) ou (pr), que ele não roda;
ao destino com Bash o bloco de provas sai como antes. Medida antes do código: 202 de 385 briefs a papel sem Bash no repositório
de controle traziam PQ (cmd). Sem rede."""
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from test_selo_e_entrega import PEDIDO, fc  # noqa: E402

BRANCH = "melhoria/exemplo-x"


class BriefSemBash(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-sem-bash-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.tmp)], check=True, env=env, timeout=60)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(PEDIDO, encoding="utf-8")
        sem_host = mock.patch.object(fc, "RAIZES_DE_BRIEF", ())
        sem_host.start()
        self.addCleanup(sem_host.stop)

    def provas(self, destino):
        with redirect_stderr(io.StringIO()):
            texto, rc, erros = fc.montar_brief(self.tmp, "exemplo", destino, BRANCH, "develop", "codigo")
        self.assertEqual(rc, 0, erros)
        bloco = texto[texto.index("## Pronto quando"):texto.index("## Relatório")]
        return [linha for linha in bloco.splitlines() if linha.startswith("- PQ-")]

    def test_destino_sem_bash_so_leva_prova_de_arquivo(self):
        for destino in ("forge:software-architect", "forge:ux-designer"):
            with self.subTest(destino=destino):
                provas = self.provas(destino)
                self.assertTrue(provas)
                self.assertEqual([p for p in provas if not p.startswith("- PQ-N (arquivo): ")], [])

    def test_destino_com_bash_mantem_as_provas_de_comando(self):
        provas = self.provas("forge:node-backend")
        self.assertIn("- PQ-N (arquivo): `test -e <caminho>`", "\n".join(provas))
        self.assertTrue(any(p.startswith("- PQ-N (cmd): `<comando>`") for p in provas))
        self.assertTrue(any(p.startswith(f"- PQ-N (push): `git ls-remote origin refs/heads/{BRANCH}`") for p in provas))

    def test_quem_tem_bash_pelo_tools_do_agente(self):
        self.assertTrue(fc.destino_sem_bash("forge:software-architect"))
        self.assertTrue(fc.destino_sem_bash("forge:ux-designer"))
        self.assertFalse(fc.destino_sem_bash("forge:tech-lead"))
        self.assertFalse(fc.destino_sem_bash("forge:nao-existe"))

    def test_agente_sem_tools_herda_o_bash(self):
        agente = self.tmp / "agente.md"
        agente.write_text("---\nname: x\nmodel: opus\n---\ntools: Read\n", encoding="utf-8")  # tools fora do cabeçalho não vale
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))
        agente.write_text("---\nname: x\ntools: Read, Bash(git:*)\n---\n", encoding="utf-8")
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))
        agente.write_bytes(b"---\ntools: Read\xff\n---\n")
        with mock.patch.object(fc, "agente_no_plugin", return_value=agente):
            self.assertFalse(fc.destino_sem_bash("forge:x"))


if __name__ == "__main__":
    unittest.main()
