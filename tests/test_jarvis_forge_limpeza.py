"""LIMPEZA-CLONES-VELHOS, PR-9 de docs/arquitetura/limpeza-clones-velhos.md: o `jarvis-forge` limpa as cópias sem uso com
`--limpar` e ao fechar a sessão, sempre pela `forge-copia varrer --apagar` da cópia vigente, rodada a partir do ~/Forge.

Mundo temporário: HOME com ~/Forge e a cópia vigente (só o `.git` e o `bin/forge-copia` falso, em Python, que grava cwd,
argumentos e se rodou isolado, `python3 -I`),
`git`, `claude` e `tmux` falsos no PATH (molde de `tests.test_forge.JarvisForgeVigente`). Ambiente sem `GIT_*` nem `FORGE_*`
herdados (AR-4). Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_forge_limpeza
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
from ambiente_git import sem_git_herdado  # noqa: E402

SCRIPT = RAIZ / "scripts" / "jarvis-forge"

# o git falso responde o mínimo para a abertura seguir: mesma origin no ~/Forge e na vigente, nada sujo nem fora do remoto
GIT_FALSO = """case "$*" in
  *"remote get-url"*) echo https://exemplo.invalido/Forge.git ;;
  *"symbolic-ref"*) echo develop ;;
  *"rev-list --count"*) echo 0 ;;
  *"rev-parse"*) echo abc ;;
esac
exit 0"""
# `claude plugin list` (o canal do Telegram) não conta como sessão
CLAUDE_FALSO = '[ "${1:-}" = plugin ] && exit 0\necho "sessao" >> "$REGISTRO_CLAUDE"\nexit "${STUB_CLAUDE_RC:-0}"'
# o tmux falso reentra no script como o de verdade: roda o comando da sessão com TMUX definido e o ambiente de um servidor
# já no ar (tmux(1): o ambiente global do servidor, não o do cliente). Do cliente passa só o que o mundo de teste precisa
# (PATH, HOME, registros e STUB_*); FORGE_* só chega pelo `env` do próprio comando, como no tmux real.
TMUX_FALSO = """case "${1:-}" in
  has-session) exit 1 ;;
  new-session)
    servidor=(PATH="$PATH" HOME="$HOME" XDG_STATE_HOME="$XDG_STATE_HOME" REGISTRO_COPIA="$REGISTRO_COPIA" TMUX=falso
              REGISTRO_CLAUDE="$REGISTRO_CLAUDE")
    for v in $(compgen -e); do case "$v" in STUB_*) servidor+=("$v=${!v}") ;; esac; done
    exec env -i "${servidor[@]}" bash -c "${@: -1}" ;;
esac
exit 0"""
# a vigente nova tem o subcomando ("varrer" nas escolhas do argparse, como em bin/forge-copia); sono via exec, sem filho órfão
COPIA_FALSA = """#!/usr/bin/env python3
# p.add_argument("modo", choices=("clone", "worktree", "limpar", "varrer"))
import os, sys
with open(os.environ["REGISTRO_COPIA"], "a", encoding="utf-8") as f:
    f.write(f"{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}\\n")
print("varrer: 0 cópias apagadas", flush=True)
if os.environ.get("STUB_COPIA_SONO"):
    os.execvp("sleep", ["sleep", os.environ["STUB_COPIA_SONO"]])
sys.exit(int(os.environ.get("STUB_COPIA_RC", "0")))
"""


class Limpeza(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        tmp = Path(self._tmp.name)
        self.home = tmp / "home"
        self.forge = self.home / "Forge"
        self.forge.mkdir(parents=True)
        self.vigente = self.home / ".local/share/forge/vigente"
        (self.vigente / ".git").mkdir(parents=True)
        (self.vigente / "bin").mkdir()
        self.copia = self.vigente / "bin" / "forge-copia"
        self.copia.write_text(COPIA_FALSA, encoding="utf-8")
        self.copia.chmod(0o755)
        bin_falso = tmp / "bin"
        bin_falso.mkdir()
        for nome, corpo in (("git", GIT_FALSO), ("claude", CLAUDE_FALSO), ("tmux", TMUX_FALSO)):
            self.escrever(bin_falso / nome, corpo)
        self.reg_copia, self.reg_claude = tmp / "copia.log", tmp / "claude.log"
        self.estado = tmp / "estado"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "STUB_", "XDG_")) and k not in ("TMUX", "CLAUDE_PROJECT_DIR")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO_COPIA=str(self.reg_copia), REGISTRO_CLAUDE=str(self.reg_claude),
                                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    @property
    def LIMPEZA(self):
        """a única chamada esperada: varrer --apagar a partir do ~/Forge, num python3 -I (o desenho, linha 26; AR-5)"""
        return [f"{self.forge}|varrer --apagar|isolado=1"]

    @staticmethod
    def escrever(caminho, corpo):
        caminho.write_text(f"#!/usr/bin/env bash\n{corpo}\n", encoding="utf-8")
        caminho.chmod(0o755)

    def rodar(self, *args, **env):
        return subprocess.run(["bash", str(SCRIPT), *args], env={**self.env, **env}, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=60, cwd=self._tmp.name)

    def chamadas_copia(self):
        return self.reg_copia.read_text().splitlines() if self.reg_copia.exists() else []

    def sessoes(self):
        return len(self.reg_claude.read_text().splitlines()) if self.reg_claude.exists() else 0

    # ataque 1
    def test_limpar_roda_varrer_apagar_da_vigente_no_forge_e_sai_com_o_rc_dela(self):
        r = self.rodar("--limpar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.chamadas_copia(), self.LIMPEZA)
        self.assertEqual(self.sessoes(), 0, "--limpar não abre o claude")
        self.reg_copia.unlink()
        r = self.rodar("--limpar", STUB_COPIA_RC="3")
        self.assertEqual(r.returncode, 3, "AR-6: o rc da ferramenta decide a saída do --limpar")

    # ataque 2
    def test_fechar_a_sessao_limpa_uma_vez_e_preserva_o_rc_do_claude(self):
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="7")
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertEqual(self.sessoes(), 1)
        self.assertEqual(self.chamadas_copia(), self.LIMPEZA)
        self.assertIn("FORGE_LIMPEZA=0 desliga", r.stderr)

    # ataque 3
    def test_limpeza_que_falha_avisa_e_nao_vira_o_rc_da_sessao(self):
        r = self.rodar("--sem-tmux", STUB_COPIA_RC="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        aviso = [linha for linha in r.stderr.splitlines() if "aviso: a limpeza das cópias saiu com 1" in linha]
        self.assertEqual(len(aviso), 1, r.stderr)

    def test_limpeza_que_passa_do_teto_e_cortada_e_avisa(self):
        inicio = time.monotonic()
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="5", STUB_COPIA_SONO="20", FORGE_LIMPEZA_TETO="1")
        self.assertLess(time.monotonic() - inicio, 15, "o teto não cortou a limpeza")
        self.assertEqual(r.returncode, 5, r.stderr)
        self.assertIn("passou do teto de 1 s", r.stderr)

    def test_teto_fora_da_faixa_recusa_antes_de_abrir(self):
        for valor in ("0", "301", "1e3", "-5", "abc", "0300x"):
            with self.subTest(valor=valor):
                r = self.rodar("--sem-tmux", FORGE_LIMPEZA_TETO=valor)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("FORGE_LIMPEZA_TETO", r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas_copia()), (0, []))
        self.assertEqual(self.rodar("--sem-tmux", FORGE_LIMPEZA_TETO="300").returncode, 0)

    # ataque 4
    def test_forge_limpeza_0_desliga_e_valor_estranho_recusa(self):
        r = self.rodar("--sem-tmux", FORGE_LIMPEZA="0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas_copia()), (1, []))
        r = self.rodar("--sem-tmux", FORGE_LIMPEZA="abc")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("FORGE_LIMPEZA deve ser 0", r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas_copia()), (1, []), "recusa antes de abrir o claude e sem limpar")

    # ataque 5
    def test_vigente_sem_varrer_avisa_e_limpar_sai_1_sem_usar_o_forge(self):
        # ferramenta no ~/Forge/bin nunca é usada: a ferramenta é a da vigente
        (self.forge / "bin").mkdir()
        (self.forge / "bin" / "forge-copia").write_text(COPIA_FALSA, encoding="utf-8")
        (self.forge / "bin" / "forge-copia").chmod(0o755)
        self.escrever(self.copia, 'echo "forge-copia 0.49.1" >> "$REGISTRO_COPIA"')  # a 0.49.1: sem o subcomando
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="4")
        self.assertEqual(r.returncode, 4, r.stderr)
        self.assertIn("atualize a vigente", r.stderr)
        r = self.rodar("--limpar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("atualize a vigente", r.stderr)
        self.copia.unlink()
        r = self.rodar("--limpar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(self.chamadas_copia(), [])

    def test_a_forge_copia_do_repositorio_passa_na_conferencia_do_subcomando(self):
        """a conferência procura `"varrer"` na ferramenta; se o argparse do bin/forge-copia mudar, a limpeza viraria só aviso"""
        self.assertIn('"varrer"', (RAIZ / "bin" / "forge-copia").read_text(encoding="utf-8"))

    # ataque 6
    def test_limpar_nao_combina_com_dev_nem_atualizar_vigente(self):
        for outro in ("--dev", "--atualizar-vigente"):
            with self.subTest(outro=outro):
                r = self.rodar("--limpar", outro)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("não combina", r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas_copia()), (0, []))

    # ataque 7
    def test_dentro_do_tmux_limpa_uma_vez_por_sessao(self):
        r = self.rodar(STUB_CLAUDE_RC="6")
        self.assertEqual(r.returncode, 6, r.stderr)
        self.assertEqual(self.sessoes(), 1)
        self.assertEqual(len(self.chamadas_copia()), 1, self.chamadas_copia())

    # ataque 7b (review A1): com um servidor tmux já no ar, a sessão nova não herda o FORGE_* do terminal do dono
    def test_dentro_do_tmux_o_opt_out_e_o_teto_chegam_a_sessao(self):
        r = self.rodar(FORGE_LIMPEZA="0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.sessoes(), self.chamadas_copia()), (1, []), "FORGE_LIMPEZA=0 perdido na reentrada do tmux")
        inicio = time.monotonic()
        r = self.rodar(STUB_CLAUDE_RC="5", STUB_COPIA_SONO="20", FORGE_LIMPEZA_TETO="1")
        self.assertLess(time.monotonic() - inicio, 15, "FORGE_LIMPEZA_TETO perdido na reentrada do tmux")
        self.assertEqual(r.returncode, 5, r.stderr)
        self.assertIn("passou do teto de 1 s", r.stderr)

    # ataque 7c (segurança A1): a ferramenta roda num python3 -I, que ignora PYTHONPATH e o site do usuário
    def test_a_ferramenta_roda_isolada_mesmo_com_pythonpath(self):
        injetado = Path(self._tmp.name) / "injetado"
        injetado.mkdir()
        (injetado / "sitecustomize.py").write_text("raise SystemExit(99)\n", encoding="utf-8")
        r = self.rodar("--limpar", PYTHONPATH=str(injetado))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.chamadas_copia(), self.LIMPEZA)

    # ataque 8
    def test_ajuda_mostra_o_limpar(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--limpar", r.stdout)
        self.assertIn("-h, --help", r.stdout)


if __name__ == "__main__":
    unittest.main()
