"""AGENTE-ENCERRA-NA-ENTREGA (a) (v048 E14.832): `forge-status --agentes` mostra os agentes vivos e os parados, lidos do
registro de agentes (`agentes.json` do hook `agentes`). Subprocesso com o ambiente limpo e o Python com `-I`."""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
STATUS = RAIZ / "bin" / "forge-status"
VIVO = "a" + "1" * 16
AUTOR = "a" + "2" * 16
MORTO = "a" + "3" * 16
VELHO = "a" + "4" * 16


class StatusAgentes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-status-agentes-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projeto = self.tmp / "projeto"
        (self.projeto / ".forge" / "run").mkdir(parents=True)
        (self.projeto / ".forge" / "versao").write_text("0.48.4\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.projeto)], check=True, env=sem_git_herdado(HOME=str(self.tmp)))
        self.agora = time.time()

    def gravar(self, estado):
        (self.projeto / ".forge" / "run" / "agentes.json").write_text(json.dumps(estado), encoding="utf-8")

    def rodar(self, pasta=None):
        r = subprocess.run([sys.executable, "-I", str(STATUS), "--agentes", "--raiz", str(pasta or self.projeto)],
                           capture_output=True, text=True, env=sem_git_herdado(HOME=str(self.tmp)), timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_vivos_e_parados_do_registro(self):
        """O vivo, o autor parado (retomável) e a lápide (liberado); o autor que voltou a rodar só conta como vivo."""
        self.gravar({"agentes": [{"id": VIVO, "tipo": "forge:qa", "descricao": "QA do item", "desde": self.agora - 120,
                                  "branches": ["melhoria/x"]}],
                     "autores": [{"id": AUTOR, "desde": self.agora - 300, "escrita": ["melhoria/y"]},
                                 {"id": VIVO, "desde": self.agora - 600, "escrita": ["melhoria/x"]}],
                     "lapides": [{"id": MORTO, "desde": self.agora - 60, "descricao": "d", "branches": ["melhoria/z"]}]})
        self.assertEqual(self.rodar(), [
            "agentes: 1 vivos, 2 parados",
            f"agente vivo: {VIVO} · forge:qa · melhoria/x · há 2 min · QA do item",
            f"agente parado: {AUTOR} · retomável · melhoria/y · há 5 min",
            f"agente parado: {MORTO} · liberado · melhoria/z · há 1 min"])

    def test_vencidos_pelo_prazo_do_projeto_ficam_fora(self):
        """O `expiracao_horas` do projeto vale para vivos e parados, como no hook."""
        (self.projeto / ".forge" / "config.json").write_text(json.dumps({"expiracao_horas": 1}), encoding="utf-8")
        self.gravar({"agentes": [{"id": VELHO, "tipo": "forge:qa", "desde": self.agora - 7200}],
                     "autores": [{"id": AUTOR, "desde": self.agora - 7200, "escrita": ["melhoria/y"]}]})
        self.assertEqual(self.rodar(), ["agentes: 0 vivos, 0 parados"])

    def test_reserva_sem_id_tipo_branch_nem_descricao(self):
        """A reserva ainda sem SubagentStart: os campos ausentes têm o texto de sobra, nunca `None`."""
        self.gravar({"agentes": [{"id": None, "desde": self.agora - 30}]})
        self.assertEqual(self.rodar(), ["agentes: 1 vivos, 0 parados", "agente vivo: reserva · ? · sem branch · há 0 min"])

    def test_lapide_sem_id_fica_fora(self):
        self.gravar({"agentes": [], "lapides": [{"id": None, "desde": self.agora - 60, "branches": ["melhoria/z"]}]})
        self.assertEqual(self.rodar(), ["agentes: 0 vivos, 0 parados"])

    def test_registro_ilegivel_vira_linha_e_sai_com_zero(self):
        (self.projeto / ".forge" / "run" / "agentes.json").write_text("{quebrado", encoding="utf-8")
        linhas = self.rodar()
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith("agentes: registro ilegível ("), linhas)

    def test_fora_de_projeto(self):
        fora = self.tmp / "fora"
        fora.mkdir()
        self.assertEqual(self.rodar(fora), ["agentes: fora de um projeto do Forge"])


if __name__ == "__main__":
    unittest.main()
