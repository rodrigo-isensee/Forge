"""LIMPEZA-CLONES-VELHOS, PR-9 de docs/arquitetura/limpeza-clones-velhos.md: o `jarvis-forge` limpa as cópias sem uso com
`--limpar` e ao fechar a sessão, sempre pela `forge-copia varrer --apagar` da cópia vigente, rodada a partir do ~/Forge.
Corte C10b do COPIA-LEVE-DISCO (D3 = 4b): ao fechar, depois do `varrer --apagar`, o `varrer --apagar --enviadas`, no que
sobra do mesmo teto, se a vigente tem o modo (os testes do C10b, no fim).
LACO-SANDBOX-RUNTIME-INERTE (v052 E900.632): com SANDBOX_RUNTIME herdada, a abertura avisa que a limpeza periódica não roda.

Mundo temporário: HOME com ~/Forge e a cópia vigente (só o `.git` e o `bin/forge-copia` falso, em Python, que grava cwd,
argumentos e se rodou isolado, `python3 -I`),
`git`, `claude` e `tmux` falsos no PATH (molde de `tests.test_forge.JarvisForgeVigente`). Ambiente sem `GIT_*`, `FORGE_*` nem
`SANDBOX_RUNTIME` herdados (AR-4). Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_forge_limpeza
"""
import os
import shutil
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
# a vigente nova tem o subcomando e o modo ("varrer" nas escolhas e "--enviadas" no argparse, como em bin/forge-copia); sono
# via exec, sem filho órfão; STUB_*_ENVIADAS valem só no --enviadas, STUB_SONO_APAGAR (time.sleep) só no varrer --apagar
COPIA_FALSA = """#!/usr/bin/env python3
# p.add_argument("modo", choices=("clone", "worktree", "limpar", "varrer"))
# p.add_argument("--enviadas", action="store_true")
import os, sys, time
with open(os.environ["REGISTRO_COPIA"], "a", encoding="utf-8") as f:
    f.write(f"{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}\\n")
print("varrer: 0 cópias apagadas", flush=True)
sufixo = "_ENVIADAS" if sys.argv[-1].endswith("enviadas") else ""  # sem o modo entre aspas: é o que o atalho procura
if not sufixo and os.environ.get("STUB_SONO_APAGAR"):
    time.sleep(float(os.environ["STUB_SONO_APAGAR"]))
if os.environ.get("STUB_COPIA_SONO" + sufixo):
    os.execvp("sleep", ["sleep", os.environ["STUB_COPIA_SONO" + sufixo]])
sys.exit(int(os.environ.get("STUB_COPIA_RC" + sufixo, os.environ.get("STUB_COPIA_RC", "0"))))
"""
# o timeout falso grava o teto que a forge-copia recebeu e roda o comando sem cortar (com STUB_TETO_CORTA, corta na hora): o teto do --enviadas é o que sobrou do varrer --apagar
TIMEOUT_FALSO = ('case "$*" in *forge-copia*) echo "$1" >> "$REGISTRO_TETO"; [ -z "${STUB_TETO_CORTA:-}" ] || exit 124 ;; esac\n'
                 'shift\nexec "$@"')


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
        self.estado, self.reg_teto = tmp / "estado", tmp / "teto.log"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "STUB_", "XDG_")) and k not in ("TMUX", "CLAUDE_PROJECT_DIR", "SANDBOX_RUNTIME")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO_COPIA=str(self.reg_copia), REGISTRO_CLAUDE=str(self.reg_claude),
                                   REGISTRO_TETO=str(self.reg_teto), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                                   FORGE_BASE="0")  # a base na abertura é de tests.test_jarvis_forge_base_abertura

    @property
    def LIMPEZA(self):
        """a única chamada esperada: varrer --apagar a partir do ~/Forge, num python3 -I (o desenho, linha 26; AR-5)"""
        return [f"{self.forge}|varrer --apagar|isolado=1"]

    @property
    def FECHAR(self):
        """ao fechar (C10b): o varrer --apagar (fim do item) e depois o --apagar --enviadas, os dois da vigente e isolados"""
        return [*self.LIMPEZA, f"{self.forge}|varrer --apagar --enviadas|isolado=1"]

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
        self.assertEqual(self.chamadas_copia(), self.FECHAR)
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
        self.assertEqual(self.chamadas_copia(), self.FECHAR)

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

    # C10b (D3 = 4b): os ataques da tabela "Ataques antes do código" que cabem ao atalho. A URL fora da lista positiva e a
    # cópia recém-usada são da própria forge-copia (tests.test_forge_copia_varrer).
    def tetos(self):
        return [int(t) for t in self.reg_teto.read_text().split()] if self.reg_teto.exists() else []

    # A1 do review do PR 1500: os critérios somam; o --enviadas sozinho deixaria a cópia de item mesclado por squash
    def test_limpar_a_mao_segue_so_com_o_varrer_apagar(self):
        r = self.rodar("--limpar")
        self.assertEqual((r.returncode, self.chamadas_copia()), (0, self.LIMPEZA), r.stderr)

    # ataque: ls-remote ou gh sem rede ou sem credencial (o --enviadas sai 2 sem apagar): o fim do item já rodou, o aviso
    # sai e o claude sai com o próprio código
    def test_enviadas_que_falha_avisa_e_nao_vira_o_rc_da_sessao(self):
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="7", STUB_COPIA_RC_ENVIADAS="2")
        self.assertEqual((r.returncode, self.chamadas_copia()), (7, self.FECHAR), r.stderr)
        self.assertIn("aviso: a limpeza das cópias saiu com 2", r.stderr)

    # ataque: o --apagar falho não impede o --enviadas, e o aviso dá o rc dele
    def test_apagar_que_falha_ainda_roda_o_enviadas_e_avisa(self):
        r = self.rodar("--sem-tmux", STUB_COPIA_RC="1", STUB_COPIA_RC_ENVIADAS="0")
        self.assertEqual((r.returncode, self.chamadas_copia()), (0, self.FECHAR), r.stderr)
        self.assertIn("aviso: a limpeza das cópias saiu com 1", r.stderr)

    # ataque: ls-remote ou gh pendurado; o teto corta o --enviadas
    def test_enviadas_pendurado_e_cortado_pelo_teto(self):
        inicio = time.monotonic()
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="5", STUB_COPIA_SONO_ENVIADAS="20", FORGE_LIMPEZA_TETO="2")
        self.assertLess(time.monotonic() - inicio, 15, "o teto não cortou o --enviadas")
        self.assertEqual((r.returncode, self.chamadas_copia()), (5, self.FECHAR), r.stderr)
        self.assertIn("passou do teto de 2 s", r.stderr)

    # ataque: o mesmo teto para os dois; o --enviadas recebe só o que sobrou do varrer --apagar
    def test_o_enviadas_recebe_o_que_sobrou_do_teto(self):
        self.escrever(Path(self._tmp.name) / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("--sem-tmux", STUB_SONO_APAGAR="2.3", FORGE_LIMPEZA_TETO="9")
        self.assertEqual((r.returncode, self.chamadas_copia()), (0, self.FECHAR), r.stderr)
        self.assertEqual(self.tetos()[0], 9)
        self.assertIn(self.tetos()[1], (5, 6, 7), self.tetos())  # o SECONDS arredonda; máquina carregada gasta mais de 3 s

    # ataque: o --apagar gastou o teto todo sem ser cortado; o --enviadas não roda (o `timeout 0` não teria teto)
    def test_sem_sobra_do_teto_o_enviadas_nao_roda(self):
        self.escrever(Path(self._tmp.name) / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="3", STUB_SONO_APAGAR="1.5", FORGE_LIMPEZA_TETO="1")
        self.assertEqual((r.returncode, self.chamadas_copia(), self.tetos()), (3, self.LIMPEZA, [1]), r.stderr)
        self.assertIn("passou do teto de 1 s", r.stderr)

    # ataque: vigente antiga sem o modo; só o varrer --apagar, e o aviso na tela
    def test_vigente_sem_o_modo_roda_so_o_apagar_e_avisa(self):
        self.copia.write_text(COPIA_FALSA.replace('# p.add_argument("--enviadas", action="store_true")\n', ""), encoding="utf-8")
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="4")
        self.assertEqual((r.returncode, self.chamadas_copia()), (4, self.LIMPEZA), r.stderr)
        self.assertIn("não tem 'forge-copia varrer --enviadas'", r.stderr)

    def test_a_forge_copia_do_repositorio_passa_na_conferencia_do_modo(self):
        """a conferência procura `"--enviadas"` na ferramenta; se o argparse mudar, o fechar perderia o modo em silêncio"""
        self.assertIn('"--enviadas"', (RAIZ / "bin" / "forge-copia").read_text(encoding="utf-8"))


    # ataque: o varrer --apagar cortado pelo teto encerra a limpeza, mesmo que o relógio em segundos diga que sobrou tempo
    def test_apagar_cortado_pelo_teto_nao_roda_o_enviadas(self):
        self.escrever(Path(self._tmp.name) / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="3", STUB_TETO_CORTA="1", FORGE_LIMPEZA_TETO="9")
        self.assertEqual((r.returncode, self.tetos()), (3, [9]), r.stderr)
        self.assertIn("passou do teto de 9 s", r.stderr)

    # sonda S1 da segurança (c90d224): o teto com zero à esquerda e dígito 8 ou 9 passa na validação; a conta é em base 10
    def test_teto_080_fecha_com_o_rc_do_claude_e_as_duas_limpezas(self):
        r = self.rodar("--sem-tmux", STUB_CLAUDE_RC="7", FORGE_LIMPEZA_TETO="080")
        self.assertEqual((r.returncode, self.sessoes(), self.chamadas_copia()), (7, 1, self.FECHAR), r.stderr)
        self.assertNotIn("aviso: a limpeza", r.stderr)

    # A2 do QA (c90d224): 010 é teto de 10 s, não de 8 (octal); sem sono no --apagar, sobram 10 ou 9
    def test_teto_010_e_dez_segundos_no_enviadas(self):
        self.escrever(Path(self._tmp.name) / "bin" / "timeout", TIMEOUT_FALSO)
        r = self.rodar("--sem-tmux", FORGE_LIMPEZA_TETO="010")
        self.assertEqual((r.returncode, self.chamadas_copia()), (0, self.FECHAR), r.stderr)
        self.assertIn(self.tetos()[1], (9, 10), self.tetos())

    # LACO-SANDBOX-RUNTIME-INERTE: a forge-copia recusa a passada do laço com a variável no ambiente, e só o registro sabia
    AVISO_LACO = "a limpeza periódica das cópias entregues não vai funcionar"

    def avisos_do_laco(self, r):
        return [linha for linha in (r.stdout + r.stderr).splitlines() if self.AVISO_LACO in linha]

    def test_sandbox_runtime_herdada_avisa_uma_vez_antes_da_sessao(self):
        # o laço dá três voltas com a sessão aberta: o aviso segue um só, e sai antes de o claude abrir
        bin_falso, voltas = Path(self._tmp.name) / "bin", Path(self._tmp.name) / "voltas.log"
        self.escrever(bin_falso / "sleep", f'echo "$1" >> "{voltas}"\nexec {shutil.which("sleep")} 0.05')
        self.escrever(bin_falso / "claude", CLAUDE_FALSO.replace("exit \"$", f"""echo SESSAO-ABERTA >&2
for _ in $(seq 200); do [ "$(grep -c '^600$' "{voltas}" 2>/dev/null)" -ge 3 ] && break; {shutil.which("sleep")} 0.05; done
exit "$"""))
        for valor in ("1", ""):  # a forge-copia recusa pela presença da variável, mesmo vazia
            with self.subTest(valor=valor):
                voltas.unlink(missing_ok=True)
                self.reg_copia.unlink(missing_ok=True)
                r = self.rodar("--sem-tmux", SANDBOX_RUNTIME=valor, STUB_CLAUDE_RC="7")
                self.assertEqual((r.returncode, self.chamadas_copia()), (7, self.FECHAR), r.stderr)
                self.assertGreaterEqual(voltas.read_text().split().count("600"), 3, "o laço rodou")
                avisos = self.avisos_do_laco(r)
                self.assertEqual(len(avisos), 1, r.stderr)
                self.assertIn("SANDBOX_RUNTIME", avisos[0])
                self.assertIn("num terminal fora do sandbox", avisos[0])
                self.assertLess(r.stderr.index(self.AVISO_LACO), r.stderr.index("SESSAO-ABERTA"))

    def test_sem_sandbox_runtime_ou_com_a_limpeza_desligada_nao_avisa(self):
        for env in ({}, {"SANDBOX_RUNTIME": "1", "FORGE_LIMPEZA": "0"}):
            with self.subTest(env=env):
                r = self.rodar("--sem-tmux", **env)
                self.assertEqual((r.returncode, self.avisos_do_laco(r)), (0, []), r.stderr)
        self.assertEqual(self.sessoes(), 2)

    # no tmux, o laço herda o ambiente do servidor: é ele que decide o aviso, não o do terminal
    def test_no_tmux_o_aviso_segue_o_ambiente_da_sessao(self):
        r = self.rodar(SANDBOX_RUNTIME="1")
        self.assertEqual((r.returncode, self.sessoes(), self.avisos_do_laco(r)), (0, 1, []), r.stderr)
        self.escrever(Path(self._tmp.name) / "bin" / "tmux", TMUX_FALSO.replace("TMUX=falso", "TMUX=falso SANDBOX_RUNTIME=1"))
        r = self.rodar()
        self.assertEqual((r.returncode, self.sessoes(), len(self.avisos_do_laco(r))), (0, 2, 1), r.stderr)

    # com terminal, o claude toma a tela logo em seguida: a pausa de 3 s dos outros avisos vale para este também
    def test_com_terminal_o_aviso_tem_a_pausa_de_leitura(self):
        bin_falso, pausas = Path(self._tmp.name) / "bin", Path(self._tmp.name) / "pausas.log"
        self.escrever(bin_falso / "gh", 'case "$*" in "auth token") echo token-falso ;; *) echo false ;; esac')
        self.escrever(bin_falso / "sleep", f'echo "$1" >> "{pausas}"\n[ "$1" = 3 ] || exec {shutil.which("sleep")} 30')
        sem_token = dict.fromkeys(("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN"), "")  # AR-4: o aviso do token também pausa
        for env, esperado in (({"SANDBOX_RUNTIME": "1"}, 1), ({}, 0)):
            with self.subTest(env=env):
                pausas.unlink(missing_ok=True)
                mestre, terminal = os.openpty()
                try:
                    r = subprocess.run(["bash", str(SCRIPT), "--sem-tmux"], env={**self.env, **sem_token, **env}, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=terminal, timeout=60, cwd=self._tmp.name)
                finally:
                    os.close(terminal)
                    os.close(mestre)
                self.assertEqual(r.returncode, 0)
                feitas = pausas.read_text().split() if pausas.exists() else []
                self.assertEqual(feitas.count("3"), esperado, feitas)


if __name__ == "__main__":
    unittest.main()
