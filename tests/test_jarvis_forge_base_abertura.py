"""COPIA-LEVE-DISCO, P0 do desenho docs/kanban/desenho-copia-leve-2112.md (v049 E1.3180): o `jarvis-forge` atualiza a base de
objetos do origin na abertura, pela `forge-copia base --atualizar` da cópia vigente, na forma do C4 (scripts/jarvis;
tests.test_jarvis_base_abertura): num `python3 -I`, a partir do ~/Forge, com teto de 120 s, saída no registro e falha que só avisa.

Ataques de docs/kanban/ataques-copia-leve-l6a-2112.md, um teste (ou mais) por ataque:
  P0.1 ferramenta errada: só a da vigente roda; a do ~/Forge e a do PATH nunca; no --dev sem vigente, avisa e nada roda.
  P0.2 sem -I: nem o PYTHONPATH nem o forge_disco.py do ~/Forge (o cwd) entram.
  P0.3 repositório errado: o atalho chamado de outro cwd roda a ferramenta a partir do ~/Forge.
  P0.4 pendura ou falha: o teto corta (124), rc 1 e rc 2 (sandbox) só avisam com os segundos, e a sessão abre.
  P0.5 desligar: FORGE_BASE=0 não roda; outro valor recusa com rc 2 antes de abrir.
  P0.6 fora de hora: --limpar, --atualizar-vigente, a reentrada do tmux e a sessão tmux já aberta não rodam; a abertura, uma vez.
  P0.7 registro por link: o registro que é link não é escrito (o alvo fica intacto); o registro é só do dono.

Mundo temporário: HOME com ~/Forge e a cópia vigente (só o `.git`, a `bin/forge-copia` falsa em Python e o `bin/forge_disco.py`
dela), `git`, `claude`, `tmux` e `timeout` falsos no PATH (molde de tests.test_jarvis_forge_limpeza). Ambiente sem `GIT_*`,
`FORGE_*`, `XDG_*`, `PYTHONPATH`, `SANDBOX_RUNTIME` nem `TMUX` herdados (AR-4); a limpeza do fechar fica desligada
(`FORGE_LIMPEZA=0`), que é de tests.test_jarvis_forge_limpeza. Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_forge_base_abertura
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
from ambiente_git import sem_git_herdado  # noqa: E402
from test_jarvis_forge_limpeza import GIT_FALSO  # noqa: E402
from trocar_texto import trocar  # noqa: E402

SCRIPT = RAIZ / "scripts" / "jarvis-forge"
CLAUDE_FALSO = '[ "${1:-}" = plugin ] && exit 0\necho "claude|sessao" >> "$REGISTRO"\nexit "${STUB_CLAUDE_RC:-0}"'
# has-session responde pelo STUB_SESSAO_ABERTA; new-session reentra no script como o tmux de verdade (ambiente do servidor)
TMUX_FALSO = """case "${1:-}" in
  has-session) [ -n "${STUB_SESSAO_ABERTA:-}" ] && exit 0; exit 1 ;;
  new-session)
    [ -n "${STUB_SESSAO_ABERTA:-}" ] && exit 0
    exec env -i PATH="$PATH" HOME="$HOME" XDG_STATE_HOME="$XDG_STATE_HOME" REGISTRO="$REGISTRO" TMUX=falso bash -c "${@: -1}" ;;
esac
exit 0"""
# a forge-copia falsa da vigente: grava cwd, argumentos, se rodou isolada, de onde veio o forge_disco e o que leu da entrada
COPIA_FALSA = """#!/usr/bin/env python3
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # como a forge-copia: o -I tira a pasta do script
import forge_disco
time.sleep(int(os.environ.get("STUB_COPIA_DORME", "0")))
entrada = sys.stdin.read() if not sys.stdin.isatty() else "tty"
with open(os.environ["REGISTRO"], "a", encoding="utf-8") as f:
    f.write(f"@ROTULO@|{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}|disco={forge_disco.ORIGEM}|entrada={entrada!r}\\n")
if not os.environ.get("STUB_COPIA_MUDA"):
    print("forge-copia: aviso: o git da base falhou" if os.environ.get("STUB_COPIA_RC") else "forge-copia: base de objetos em dia",
          file=sys.stderr)
sys.exit(int(os.environ.get("STUB_COPIA_RC", "0")))
"""
# o módulo e o sitecustomize que só um python3 sem -I importaria (PYTHONPATH): gravam um marcador
MARCADOR = 'import os\nopen(os.environ["MARCADOR"], "a").write("@ROTULO@\\n")\nORIGEM = "@ROTULO@"\n'
# o timeout falso grava o teto da forge-copia e a roda (com STUB_TETO_CORTA, corta como o de verdade: 124)
TIMEOUT_FALSO = ('case "$*" in *forge-copia*) echo "teto|$1" >> "$REGISTRO"; [ -z "${STUB_TETO_CORTA:-}" ] || exit 124 ;; esac\n'
                 'shift\nexec "$@"')


class BaseNaAberturaDoForge(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = tmp = Path(self._tmp.name)
        self.home = tmp / "home"
        self.forge = self.home / "Forge"
        (self.forge / "bin").mkdir(parents=True)
        self.vigente = self.home / ".local/share/forge/vigente"
        (self.vigente / ".git").mkdir(parents=True)
        (self.vigente / "bin").mkdir()
        self.escrever(self.vigente / "bin/forge-copia", trocar(COPIA_FALSA, "@ROTULO@","vigente"))
        (self.vigente / "bin/forge_disco.py").write_text('ORIGEM = "vigente"\n', encoding="utf-8")
        # P0.1 e P0.2: a ferramenta e o módulo do ~/Forge (o cwd), e o que só o PYTHONPATH traria
        self.escrever(self.forge / "bin/forge-copia", trocar(COPIA_FALSA, "@ROTULO@","do-forge"))
        (self.forge / "forge_disco.py").write_text(trocar(MARCADOR, "@ROTULO@","disco-do-forge"), encoding="utf-8")
        (self.forge / "bin/forge_disco.py").write_text(trocar(MARCADOR, "@ROTULO@","disco-do-forge-bin"), encoding="utf-8")
        pythonpath = tmp / "pythonpath"
        pythonpath.mkdir()
        (pythonpath / "forge_disco.py").write_text(trocar(MARCADOR, "@ROTULO@","disco-do-pythonpath"), encoding="utf-8")
        (pythonpath / "sitecustomize.py").write_text(trocar(MARCADOR, "@ROTULO@","site-do-pythonpath"), encoding="utf-8")
        bin_falso = tmp / "bin"
        bin_falso.mkdir()
        for nome, corpo in (("git", GIT_FALSO), ("claude", CLAUDE_FALSO), ("tmux", TMUX_FALSO), ("timeout", TIMEOUT_FALSO), ("gh", "exit 1")):
            self.escrever(bin_falso / nome, f"#!/usr/bin/env bash\n{corpo}\n")
        self.escrever(bin_falso / "forge-copia", trocar(COPIA_FALSA, "@ROTULO@","do-path"))
        self.registro, self.marcador = tmp / "registro.log", tmp / "marcador.log"
        self.estado = tmp / "estado"
        self.outro = tmp / "outro"  # P0.3: o cwd do dono, que não é git
        self.outro.mkdir()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("FORGE_", "STUB_", "XDG_", "CLAUDE_", "GH_", "GITHUB_")) and k not in ("TMUX", "PYTHONPATH", "SANDBOX_RUNTIME")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO=str(self.registro), MARCADOR=str(self.marcador), PYTHONPATH=str(pythonpath),
                                   FORGE_LIMPEZA="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    @staticmethod
    def escrever(caminho, corpo):
        caminho.write_text(corpo, encoding="utf-8")
        caminho.chmod(0o755)

    def rodar(self, *args, tmux=False, **env):
        if not tmux and not {"--limpar", "--atualizar-vigente"} & set(args):
            args = ("--sem-tmux", *args)
        return subprocess.run(["bash", str(SCRIPT), *args], env={**self.env, **env}, capture_output=True, text=True,
                              input="segredo\n", timeout=60, cwd=self.outro)

    def linhas(self):
        return self.registro.read_text(encoding="utf-8").splitlines() if self.registro.exists() else []

    @property
    def BASE(self):
        """a chamada esperada: teto de 120 s, a forge-copia da vigente no ~/Forge, isolada, com o módulo dela, sem entrada"""
        return ["teto|120", f"vigente|{self.forge}|base --atualizar|isolado=1|disco=vigente|entrada=''"]

    @property
    def arquivo_registro(self):
        return self.estado / "forge" / "base-na-abertura-forge.log"

    def sem_marcador(self):
        self.assertFalse(self.marcador.exists(), self.marcador.read_text() if self.marcador.exists() else "")

    # caminho feliz, P0.1, P0.2 e P0.3: só a da vigente, isolada, a partir do ~/Forge; a linha com os segundos; o registro
    def test_abertura_roda_so_a_forge_copia_da_vigente_isolada_no_forge(self):
        r = self.rodar(STUB_CLAUDE_RC="7")
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertEqual(self.linhas(), [*self.BASE, "claude|sessao"])
        self.assertRegex(r.stderr, r"jarvis-forge: base de objetos em dia em \d+ s \(forge-copia base --atualizar; FORGE_BASE=0 desliga\)")
        self.assertIn("base de objetos em dia", self.arquivo_registro.read_text(encoding="utf-8"))
        self.assertEqual(self.arquivo_registro.stat().st_mode & 0o077, 0, oct(self.arquivo_registro.stat().st_mode))
        self.sem_marcador()

    # P0.4: os segundos da linha são os da forge-copia
    def test_os_segundos_da_linha_sao_os_da_forge_copia(self):
        r = self.rodar(STUB_COPIA_DORME="2")
        segundos = re.search(r"base de objetos em dia em (\d+) s", r.stderr)
        self.assertIsNotNone(segundos, r.stderr)
        self.assertTrue(2 <= int(segundos.group(1)) < 30, r.stderr)

    # P0.1: no --dev com a vigente, a da vigente (nunca a da cópia de trabalho)
    def test_dev_com_vigente_roda_a_da_vigente(self):
        r = self.rodar("--dev")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), [*self.BASE, "claude|sessao"])
        self.sem_marcador()

    # P0.1: no --dev sem vigente, avisa e nada roda (nem a do ~/Forge, nem a do PATH)
    def test_dev_sem_vigente_avisa_e_nao_roda_nada(self):
        for nome in ("bin/forge-copia", "bin/forge_disco.py"):
            (self.vigente / nome).unlink()
        (self.vigente / "bin").rmdir()
        (self.vigente / ".git").rmdir()
        self.vigente.rmdir()
        r = self.rodar("--dev")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertIn("jarvis-forge: aviso: a cópia vigente não tem a forge-copia", r.stderr)
        self.sem_marcador()

    # P0.1: a forge-copia da vigente sem execução: nada roda no lugar dela
    def test_forge_copia_da_vigente_sem_execucao_nao_roda_e_avisa(self):
        (self.vigente / "bin/forge-copia").chmod(0o644)
        r = self.rodar()
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertIn("a base de objetos não foi atualizada", r.stderr)

    # P0.4: o teto corta; aviso com o teto e os segundos; a sessão abre com o rc do claude
    def test_teto_corta_avisa_e_a_sessao_abre(self):
        r = self.rodar(STUB_TETO_CORTA="1", STUB_CLAUDE_RC="3")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertEqual(self.linhas(), ["teto|120", "claude|sessao"])
        self.assertRegex(r.stderr, r"aviso: a base de objetos passou do teto de 120 s \(\d+ s\) e foi cortada")

    # P0.4: rc 1 (git da base) e rc 2 (recusa no sandbox): uma linha de aviso com o rc e os segundos, e a sessão abre
    def test_falha_da_forge_copia_avisa_e_a_sessao_abre(self):
        for rc in ("1", "2"):
            with self.subTest(rc=rc):
                self.registro.unlink(missing_ok=True)
                r = self.rodar(STUB_COPIA_RC=rc, STUB_CLAUDE_RC="5", SANDBOX_RUNTIME="1")
                self.assertEqual((r.returncode, self.linhas()), (5, [*self.BASE, "claude|sessao"]), r.stderr)
                avisos = [linha for linha in r.stderr.splitlines() if "a base de objetos não foi atualizada" in linha]
                self.assertEqual(len(avisos), 1, r.stderr)
                self.assertRegex(avisos[0], rf"\(rc {rc}, \d+ s\): forge-copia: aviso: o git da base falhou; a sessão abre")

    # P0.4: a forge-copia falha sem imprimir: o aviso diz que o registro ficou vazio
    def test_registro_vazio_e_dito(self):
        r = self.rodar(STUB_COPIA_RC="1", STUB_COPIA_MUDA="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stderr, r"\(rc 1, \d+ s\): sem saída no registro .*base-na-abertura-forge\.log, que ficou vazio")

    # P0.4: estado que não se escreve: o aviso diz que o registro não foi escrito, e a sessão abre
    def test_registro_que_nao_se_escreve_avisa(self):
        self.estado.write_text("não é pasta\n", encoding="utf-8")
        r = self.rodar()
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertRegex(r.stderr, r"\(rc 1, \d+ s\): sem saída, o registro .*base-na-abertura-forge\.log não foi escrito")

    # P0.5: FORGE_BASE=0 desliga
    def test_forge_base_0_desliga(self):
        r = self.rodar(FORGE_BASE="0")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertNotIn("base de objetos", r.stderr)

    # P0.5: valor que não é 0 nem 1 recusa com rc 2 antes de abrir (nem a base, nem a sessão)
    def test_forge_base_invalido_recusa_antes_de_abrir(self):
        for valor in ("2", "abc", "01", "-1"):
            with self.subTest(valor=valor):
                self.registro.unlink(missing_ok=True)
                r = self.rodar(FORGE_BASE=valor)
                self.assertEqual((r.returncode, self.linhas()), (2, []), r.stderr)
                self.assertIn("jarvis-forge: FORGE_BASE deve ser 0", r.stderr)

    # P0.6: com o tmux, roda uma vez no processo de fora; a reentrada não roda de novo
    def test_com_tmux_roda_uma_vez(self):
        r = self.rodar(tmux=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), [*self.BASE, "claude|sessao"])

    # P0.6: a reentrada (FORGE_ABERTURA_FEITA) e a sessão tmux já aberta não rodam
    def test_reentrada_e_sessao_aberta_nao_rodam(self):
        r = self.rodar(FORGE_ABERTURA_FEITA="1")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.registro.unlink()
        r = self.rodar(tmux=True, STUB_SESSAO_ABERTA="1")
        self.assertEqual((r.returncode, self.linhas()), (0, []), r.stderr)

    # P0.6: --limpar e --atualizar-vigente não rodam a base
    def test_limpar_e_atualizar_vigente_nao_rodam(self):
        for opcao in ("--limpar", "--atualizar-vigente"):
            with self.subTest(opcao=opcao):
                self.registro.unlink(missing_ok=True)
                self.rodar(opcao)
                self.assertFalse([linha for linha in self.linhas() if "base --atualizar" in linha or linha.startswith("teto|")])

    # P0.7: o registro que é link não é escrito: o alvo fica intacto, um aviso, a sessão abre
    def test_registro_que_e_link_nao_e_escrito(self):
        alvo = self.tmp / "alvo.txt"
        alvo.write_text("intacto\n", encoding="utf-8")
        self.arquivo_registro.parent.mkdir(parents=True)
        self.arquivo_registro.symlink_to(alvo)
        r = self.rodar()
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "intacto\n")
        self.assertIn("é um link; não escrevi nele", r.stderr)

    # P0.7: o registro existente é reescrito (não cresce) e segue só do dono
    def test_registro_existente_e_reescrito_so_do_dono(self):
        self.rodar()
        self.rodar()
        self.assertEqual(self.arquivo_registro.read_text(encoding="utf-8"), "forge-copia: base de objetos em dia\n")
        self.assertEqual(self.arquivo_registro.stat().st_mode & 0o077, 0)

    def test_ajuda_mostra_a_base(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FORGE_BASE=0 desliga", r.stdout)
        self.assertNotIn("set -euo", r.stdout)


if __name__ == "__main__":
    unittest.main()
