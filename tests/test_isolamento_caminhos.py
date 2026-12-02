"""E14.1373 (AMBIENTE-CAMINHOS-DO-ISOLAMENTO): a abertura do `jarvis` e do `jarvis-forge` prova o isolamento do Bash antes de abrir a
sessão. Isolamento quebrado (atalho de uma pasta escondida sem destino: o bwrap recusa todo comando) para a abertura com o comando
de conserto, sem chamar o `claude`; isolamento em ordem abre. O bwrap do teste é falso e emula a recusa de montar sobre o que não existe;
o `claude` falso só registra a chamada. A prova em si (container novo, atalho, permissões) é de `test_preparar_estacao`."""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_preparar_estacao import BWRAP_EMULADO  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


def executavel(caminho: Path, texto: str) -> None:
    caminho.write_text(texto, encoding="utf-8")
    caminho.chmod(caminho.stat().st_mode | stat.S_IXUSR)


class AberturaProvaOIsolamento(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.home, self.falsos = base / "home", base / "falsos"
        self.registro = base / "chamadas"
        self.projeto = self.home / "proj"
        for d in (self.home / ".claude", self.home / ".config", self.home / "Forge" / ".claude", self.projeto / ".claude", self.falsos):
            d.mkdir(parents=True)
        cfg = json.dumps({"sandbox": {"enabled": True, "filesystem": {"denyRead": ["~/.config/gh", "~/.claude/gh"]}}})
        (self.projeto / ".claude" / "settings.json").write_text(cfg, encoding="utf-8")
        (self.home / "Forge" / ".claude" / "settings.json").write_text(cfg, encoding="utf-8")
        executavel(self.falsos / "bwrap", BWRAP_EMULADO)
        for nome in ("claude", "tmux"):
            executavel(self.falsos / nome, f'#!/bin/bash\necho "{nome} $*" >> "{self.registro}"\nexit 0\n')

    def rodar(self, script, *args, cwd):
        env = {"HOME": str(self.home), "PATH": f"{self.falsos}:/usr/bin:/bin", "FORGE_ORIGEM": str(self.home / "Forge")}
        return subprocess.run(["bash", str(RAIZ / "scripts" / script), *args], env=env, cwd=cwd, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=120)

    def chamadas(self):
        return self.registro.read_text(encoding="utf-8") if self.registro.exists() else ""

    def quebrar(self):
        """O estado de 02/12: ~/.config/gh é atalho para ~/.claude/gh, que não existe."""
        (self.home / ".config" / "gh").symlink_to(self.home / ".claude" / "gh")

    def consertar(self):
        (self.home / ".claude" / "gh").mkdir(mode=0o700)

    def test_jarvis_com_atalho_sem_destino_nao_abre_e_mostra_o_conserto(self):
        self.quebrar()
        r = self.rodar("jarvis", "--sem-tmux", cwd=self.projeto)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o isolamento do Bash não abre", r.stderr)
        self.assertIn(f"Conserto: bash {self.home}/Forge/scripts/preparar-estacao.sh --container", r.stderr)
        self.assertNotIn("claude ", self.chamadas())

    def test_jarvis_com_isolamento_em_ordem_abre(self):
        self.quebrar()
        self.consertar()
        r = self.rodar("jarvis", "--sem-tmux", cwd=self.projeto)
        self.assertIn("isolamento: ok", r.stderr)
        self.assertIn("claude --", self.chamadas(), r.stderr)

    def test_jarvis_sem_sandbox_ligado_nao_prova_nada(self):
        self.quebrar()
        (self.projeto / ".claude" / "settings.json").write_text(json.dumps({"sandbox": {"enabled": False}}), encoding="utf-8")
        r = self.rodar("jarvis", "--sem-tmux", cwd=self.projeto)
        self.assertNotIn("isolamento", r.stderr)
        self.assertIn("claude --", self.chamadas(), r.stderr)

    def test_jarvis_forge_com_atalho_sem_destino_nao_abre_e_mostra_o_conserto(self):
        self.quebrar()
        r = self.rodar("jarvis-forge", "--sem-tmux", "--dev", cwd=self.home / "Forge")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o isolamento do Bash não abre", r.stderr)
        self.assertIn(f"Conserto: bash {self.home}/Forge/scripts/preparar-estacao.sh --container", r.stderr)
        self.assertNotIn("claude ", self.chamadas())

    def test_jarvis_forge_com_isolamento_em_ordem_passa_da_prova(self):
        self.quebrar()
        self.consertar()
        r = self.rodar("jarvis-forge", "--sem-tmux", "--dev", cwd=self.home / "Forge")
        self.assertIn("isolamento: ok", r.stderr, r.stderr)
        self.assertNotIn("o isolamento do Bash está quebrado", r.stderr)


if __name__ == "__main__":
    unittest.main()
