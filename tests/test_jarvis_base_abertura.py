"""COPIA-LEVE-DISCO, corte C4 (v049 E1.2461; desenho em docs/arquitetura/copia-leve-disco.md, E1.2460): o atalho `jarvis`
dos projetos atualiza a base de objetos do origin na abertura, pela `forge-copia base --atualizar` do próprio plugin, com a
chamada do fechar (num `python3 -I`, teto de 120 s, saída no registro, falha que só avisa), os segundos na linha da abertura
e `FORGE_BASE=0` para desligar.

Ataques antes do código (as linhas C3/C4 da tabela do desenho e as do atalho), um teste por ataque:
  A1 fetch pendurado ou sem rede: o teto corta, uma linha de aviso, a sessão abre (AR-6).
  A2 a ferramenta do repositório que o agente escreve (plugin que é work tree) ou a do PATH: nunca roda (AR-5).
  A3 `--atualizar` de dentro do sandbox: a forge-copia de verdade recusa (rc 2) e o atalho só avisa.
  A4 origin privado sem credencial (O3): a base não nasce, aviso com o rc, a sessão abre; nada pede senha (stdin vazio).
  A5 plugin sem o modo: nada roda, uma linha de aviso.
  A6 fora de projeto, no Forge (.claude-plugin) ou numa subpasta de outro repositório: nada roda.
  A7 sessão tmux já aberta (reanexa) e a volta do script dentro do tmux: nada roda de novo.
  A8 `FORGE_BASE` com valor que não é 0 nem 1: recusa antes de abrir, como o `FORGE_LIMPEZA`.

Mundo temporário: um plugin instalado falso (cópia do scripts/jarvis, `bin/forge-copia` falsa em Python que grava cwd,
argumentos, se rodou isolada e o que leu da entrada), HOME com o projeto, `claude`, `tmux`, `timeout` e `forge-doutor` falsos
no PATH. Ambiente sem `GIT_*`, `FORGE_*`, `XDG_*`, `SANDBOX_RUNTIME` nem `TMUX` herdados (AR-4); a limpeza do fechar fica
desligada (`FORGE_LIMPEZA=0`), que é de tests.test_jarvis_limpa_wt. Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_base_abertura
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
from ambiente_git import sem_git_herdado  # noqa: E402

# a sessão grava uma linha no registro de chamadas: a ordem prova que a base veio antes do claude
CLAUDE_FALSO = '[ "${1:-}" = plugin ] && exit 0\necho "claude|sessao" >> "$REGISTRO"\nexit "${STUB_CLAUDE_RC:-0}"'
# has-session responde pelo STUB_SESSAO_ABERTA; new-session reentra no script como o tmux de verdade (ambiente do servidor)
TMUX_FALSO = """case "${1:-}" in
  has-session) [ -n "${STUB_SESSAO_ABERTA:-}" ] && exit 0; exit 1 ;;
  new-session)
    [ -n "${STUB_SESSAO_ABERTA:-}" ] && exit 0
    while [ "$1" != -c ]; do shift; done; cd "$2"
    exec env -i PATH="$PATH" HOME="$HOME" XDG_STATE_HOME="$XDG_STATE_HOME" REGISTRO="$REGISTRO" TMUX=falso \\
      FORGE_JARVIS_ESPERA_TESTE=0 bash -c "${@: -1}" ;;
esac
exit 0"""
# STUB_COPIA_DORME: os segundos que a forge-copia leva (o atalho os mostra na linha da abertura); STUB_COPIA_MUDA: não imprime
COPIA_FALSA = """#!/usr/bin/env python3
import os, sys, time
time.sleep(int(os.environ.get("STUB_COPIA_DORME", "0")))
entrada = sys.stdin.read() if not sys.stdin.isatty() else "tty"
with open(os.environ["REGISTRO"], "a", encoding="utf-8") as f:
    f.write(f"copia|{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}|entrada={entrada!r}\\n")
if not os.environ.get("STUB_COPIA_MUDA"):
    print("forge-copia: aviso: o git da base falhou (rc 128); ela segue como estava" if os.environ.get("STUB_COPIA_RC") else
          "forge-copia: base de objetos em dia", file=sys.stderr)
sys.exit(int(os.environ.get("STUB_COPIA_RC", "0")))
"""
# o timeout falso grava o teto que a forge-copia recebeu e roda o comando (com STUB_TETO_CORTA, corta como o de verdade: 124)
TIMEOUT_FALSO = ('case "$*" in *forge-copia*) echo "teto|$1" >> "$REGISTRO"; [ -z "${STUB_TETO_CORTA:-}" ] || exit 124 ;; esac\n'
                 'shift\nexec "$@"')


class BaseNaAbertura(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.plugin = self.tmp / "plugin"
        (self.plugin / "scripts").mkdir(parents=True)
        (self.plugin / "bin").mkdir()
        shutil.copy(RAIZ / "scripts" / "jarvis", self.plugin / "scripts" / "jarvis")
        self.escrever(self.plugin / "bin" / "forge-copia", COPIA_FALSA, bash=False)
        self.home = self.tmp / "home"
        bin_falso = self.tmp / "bin"
        bin_falso.mkdir()
        for nome, corpo in (("claude", CLAUDE_FALSO), ("tmux", TMUX_FALSO), ("timeout", TIMEOUT_FALSO),
                            ("forge-doutor", "exit 0"), ("forge-copia", COPIA_FALSA.replace("copia|", "do-path|"))):
            self.escrever(bin_falso / nome, corpo, bash=nome != "forge-copia")
        self.registro = self.tmp / "registro.log"
        self.estado = self.tmp / "estado"
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("FORGE_", "STUB_", "XDG_", "CLAUDE_")) and k not in ("TMUX", "PYTHONPATH", "SANDBOX_RUNTIME")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO=str(self.registro), FORGE_LIMPEZA="0", FORGE_JARVIS_ESPERA_TESTE="0")
        self.projeto = self.criar_projeto("proj")

    def criar_projeto(self, nome):
        projeto = self.home / nome
        (projeto / ".forge").mkdir(parents=True)
        (projeto / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(projeto)], env=self.env, check=True, capture_output=True, timeout=30)
        return projeto

    @staticmethod
    def escrever(caminho, corpo, bash=True):
        caminho.write_text(f"#!/usr/bin/env bash\n{corpo}\n" if bash else corpo, encoding="utf-8")
        caminho.chmod(0o755)

    def rodar(self, *args, tmux=False, entrada="segredo\n", **env):
        if not tmux:
            args = ("--sem-tmux", *args)
        return subprocess.run(["bash", str(self.plugin / "scripts" / "jarvis"), *args], env={**self.env, **env},
                              capture_output=True, text=True, input=entrada, timeout=60, cwd=self.home)

    def linhas(self):
        return self.registro.read_text(encoding="utf-8").splitlines() if self.registro.exists() else []

    def base(self, projeto=None):
        """a chamada esperada: teto de 120 s, a forge-copia do plugin na raiz do projeto, isolada (AR-5), sem entrada"""
        return ["teto|120", f"copia|{projeto or self.projeto}|base --atualizar|isolado=1|entrada=''"]

    # o caminho feliz, que cai no código antigo: a base antes da sessão, os segundos na linha, o registro com a saída
    def test_abertura_atualiza_a_base_antes_da_sessao_e_mostra_os_segundos(self):
        r = self.rodar("proj", STUB_CLAUDE_RC="7")
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertEqual(self.linhas(), [*self.base(), "claude|sessao"])
        self.assertRegex(r.stderr, r"jarvis: base de objetos em dia em \d+ s \(forge-copia base --atualizar; FORGE_BASE=0 desliga\)")
        registro = self.estado / "forge" / "base-na-abertura-proj.log"
        self.assertIn("base de objetos em dia", registro.read_text(encoding="utf-8"))

    # QA A1 do PR 1556: os segundos são os da forge-copia (o C4 os lê para o critério de reversão), não um número qualquer
    def test_os_segundos_da_linha_sao_os_da_forge_copia(self):
        r = self.rodar("proj", STUB_COPIA_DORME="2")
        self.assertEqual(r.returncode, 0, r.stderr)
        segundos = re.search(r"jarvis: base de objetos em dia em (\d+) s", r.stderr)
        self.assertIsNotNone(segundos, r.stderr)
        self.assertGreaterEqual(int(segundos.group(1)), 2, r.stderr)
        self.assertLess(int(segundos.group(1)), 30, r.stderr)

    # A1 (AR-6): o teto corta o fetch pendurado; aviso com o teto e os segundos; a sessão abre e o rc é o do claude
    def test_teto_corta_avisa_e_a_sessao_abre(self):
        r = self.rodar("proj", STUB_TETO_CORTA="1", STUB_CLAUDE_RC="3")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertEqual(self.linhas(), ["teto|120", "claude|sessao"])
        self.assertRegex(r.stderr, r"aviso: a base de objetos passou do teto de 120 s \(\d+ s\) e foi cortada")

    # A2 (AR-5): plugin que é work tree (a forge-copia que o agente escreve): nada roda, nem a do PATH
    def test_plugin_que_e_work_tree_nao_roda_a_forge_copia(self):
        (self.plugin / ".git").mkdir()
        r = self.rodar("proj")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), ["claude|sessao"])

    # A2 e A5: sem a forge-copia no plugin, a do PATH (ou a do projeto) não entra no lugar; é o plugin sem o modo
    def test_sem_a_forge_copia_do_plugin_nao_usa_a_do_path(self):
        (self.plugin / "bin" / "forge-copia").unlink()
        (self.projeto / "bin").mkdir()
        self.escrever(self.projeto / "bin" / "forge-copia", COPIA_FALSA.replace("copia|", "do-projeto|"), bash=False)
        r = self.rodar("proj")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), ["claude|sessao"])
        self.assertIn("jarvis: aviso: este plugin não tem a forge-copia", r.stderr)
        self.assertNotIn("No such file", r.stderr)

    # A3: a forge-copia de verdade, de dentro do sandbox, recusa (rc 2) sem rodar git; o atalho só avisa e a sessão abre
    def test_dentro_do_sandbox_a_forge_copia_recusa_e_o_atalho_so_avisa(self):
        for nome in ("forge-copia", "forge_disco.py"):
            shutil.copy(RAIZ / "bin" / nome, self.plugin / "bin" / nome)
        r = self.rodar("proj", SANDBOX_RUNTIME="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), ["teto|120", "claude|sessao"])
        self.assertRegex(r.stderr, r"aviso: a base de objetos não foi atualizada \(rc 2, \d+ s\): forge-copia: recusado: "
                                   r"a base de objetos só se escreve fora do sandbox")
        self.assertFalse((self.estado / "forge" / "objetos").exists())

    # A4 (O3): origin privado sem credencial: a forge-copia sai 1; aviso com o rc e a última linha; nada leu a entrada
    def test_falha_do_git_da_base_avisa_com_o_rc_e_a_sessao_abre(self):
        r = self.rodar("proj", STUB_COPIA_RC="1", STUB_CLAUDE_RC="5")
        self.assertEqual(r.returncode, 5, r.stderr)
        self.assertEqual(self.linhas(), [*self.base(), "claude|sessao"])
        avisos = [linha for linha in r.stderr.splitlines() if "a base de objetos não foi atualizada" in linha]
        self.assertEqual(len(avisos), 1, r.stderr)
        self.assertRegex(avisos[0], r"\(rc 1, \d+ s\): forge-copia: aviso: o git da base falhou")

    # A5 (review A1 do PR 1556, como o limpar_ao_fechar): forge-copia sem execução no plugin: nada roda, uma linha de aviso
    def test_forge_copia_sem_execucao_nao_roda_e_avisa(self):
        (self.plugin / "bin" / "forge-copia").chmod(0o644)
        r = self.rodar("proj")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), ["claude|sessao"])
        self.assertIn("jarvis: aviso: este plugin não tem a forge-copia", r.stderr)

    # segurança A1 do PR 1556 (sonda S1): origin com credencial na URL: a recusa da forge-copia real não a mostra na tela nem
    # no registro, e o registro é só do dono
    def test_credencial_do_origin_fora_da_tela_e_do_registro(self):
        for nome in ("forge-copia", "forge_disco.py"):
            shutil.copy(RAIZ / "bin" / nome, self.plugin / "bin" / nome)
        subprocess.run(["git", "-C", str(self.projeto), "remote", "add", "origin",
                        "https://usuario:SEGREDO_FALSO@github.com/dono/repo.git"], env=self.env, check=True, timeout=30)
        r = self.rodar("proj")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stderr, r"\(rc 2, \d+ s\): forge-copia: recusado: o origin 'https://\*\*\*@github.com/dono/repo'")
        registro = self.estado / "forge" / "base-na-abertura-proj.log"
        self.assertNotIn("SEGREDO_FALSO", r.stderr + registro.read_text(encoding="utf-8"))
        self.assertEqual(registro.stat().st_mode & 0o077, 0, oct(registro.stat().st_mode))

    # QA A3 do PR 1556: o registro não pode ser escrito (estado sem escrita, como no sandbox): o aviso diz isso, sem linha vazia
    def test_registro_que_nao_se_escreve_avisa_sem_linha_vazia(self):
        self.estado.write_text("não é pasta\n", encoding="utf-8")
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertRegex(r.stderr, r"\(rc 1, \d+ s\): sem saída, o registro .*base-na-abertura-proj\.log não foi escrito; a sessão")

    # review A1 do PR 1556 (E1.2521): a forge-copia falha sem imprimir: o registro existe e ficou vazio; o aviso diz isso, não
    # que o registro não foi escrito
    def test_registro_escrito_e_vazio_nao_diz_que_nao_foi_escrito(self):
        r = self.rodar("proj", STUB_COPIA_RC="1", STUB_COPIA_MUDA="1")
        self.assertEqual((r.returncode, self.linhas()), (0, [*self.base(), "claude|sessao"]), r.stderr)
        self.assertEqual((self.estado / "forge" / "base-na-abertura-proj.log").read_text(encoding="utf-8"), "")
        self.assertNotIn("não foi escrito", r.stderr)
        self.assertRegex(r.stderr, r"\(rc 1, \d+ s\): sem saída no registro .*base-na-abertura-proj\.log, que ficou vazio; a sessão")

    # A6: sem .forge/config.json não é projeto do Forge
    def test_fora_de_projeto_nao_roda(self):
        (self.projeto / ".forge" / "config.json").unlink()
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)

    # A6: o próprio Forge (.claude-plugin) é do jarvis-forge (C3)
    def test_no_forge_nao_roda(self):
        (self.projeto / ".claude-plugin").mkdir()
        r = self.rodar("proj")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)

    # A6: subpasta de outro repositório: a raiz do git escolheria o origin do outro
    def test_subpasta_de_outro_repositorio_nao_roda(self):
        sub = self.projeto / "sub"
        (sub / ".forge").mkdir(parents=True)
        (sub / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")
        r = self.rodar("proj/sub")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)

    # A7: com o tmux, roda uma vez no processo de fora; a volta do script dentro do tmux não roda de novo
    def test_com_tmux_roda_uma_vez(self):
        r = self.rodar("proj", tmux=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.linhas(), [*self.base(), "claude|sessao"])

    # A7: a sessão tmux já aberta só é reanexada
    def test_sessao_tmux_aberta_so_reanexa(self):
        r = self.rodar("proj", tmux=True, STUB_SESSAO_ABERTA="1")
        self.assertEqual((r.returncode, self.linhas()), (0, []), r.stderr)

    # FORGE_BASE=0 desliga
    def test_forge_base_0_desliga(self):
        r = self.rodar("proj", FORGE_BASE="0")
        self.assertEqual((r.returncode, self.linhas()), (0, ["claude|sessao"]), r.stderr)
        self.assertNotIn("base de objetos", r.stderr)

    # A8: valor que não é 0 nem 1 recusa antes de abrir; QA A2 do PR 1556: a borda logo fora (2) e os vizinhos de 0 e 1
    def test_forge_base_invalido_recusa_antes_de_abrir(self):
        for valor in ("sim", "2", "01", "10", "-1"):
            with self.subTest(valor=valor):
                self.registro.unlink(missing_ok=True)
                r = self.rodar("proj", FORGE_BASE=valor)
                self.assertEqual((r.returncode, self.linhas()), (2, []), r.stderr)
                self.assertIn("jarvis: FORGE_BASE deve ser 0", r.stderr)

    def test_ajuda_mostra_a_base(self):
        r = self.rodar("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FORGE_BASE=0 desliga", r.stdout)
        self.assertNotIn("set -euo", r.stdout)


if __name__ == "__main__":
    unittest.main()
