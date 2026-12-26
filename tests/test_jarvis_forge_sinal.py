"""JARVIS-FORGE-SINAL-NA-ABERTURA (v052, E900.405): o sinal que chega enquanto o `jarvis-forge` abre o `claude` encerra o
atalho sem deixar a sessão aberta. `gh` e `claude` são falsos, o token é inventado e o PATH só tem os falsos e as ferramentas
listadas, para o `gh` e o `claude` reais nunca rodarem. Cada rodada é uma sessão nova do sistema, e a sobra é conferida por
um cano que todo descendente herda (o fim de arquivo só chega quando o último sai), sem ler /proc: o sinal só alcança processo
que o próprio teste abriu.
Rodar: python3 -m unittest tests.test_jarvis_forge_sinal
"""
import os
import select
import shutil
import signal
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
from test_jarvis_forge_limpeza import COPIA_FALSA, GIT_FALSO  # noqa: E402

COBRE = ("scripts/jarvis-forge",)
TOKEN = "SENTINELA-SINAL-4b1d"
FERRAMENTAS = ("awk", "bash", "basename", "date", "dirname", "env", "grep", "mkdir", "pgrep", "python3", "sed", "tail",
               "timeout", "tr")
# o intervalo do laço de fundo (600 s) vira 30 s, para uma sobra se encerrar sozinha; o pid fica para a limpeza do teste
SLEEP_FALSO = ('[ "$1" != 600 ] || { echo $$ >> "$PIDS_DO_LACO"; set -- 30; }\n'
               'exec "$SLEEP_REAL" "$@"')
# `gh auth token` devolve o token inventado; com ESPERA_GH, marca que começou e demora, para o sinal chegar no meio
GH_FALSO = """case "$1" in
  auth) for _ in {1..500}; do [ -s "$PIDS_DO_LACO" ] && break; sleep 0.01; done  # o laço já no sleep: fechar antes disso é outra corrida
        if [ -n "${ESPERA_GH:-}" ]; then : > "$MARCAS/gh"; sleep "$ESPERA_GH"; : > "$MARCAS/gh-fim"; fi; echo "$STUB_TOKEN" ;;
  api) echo false ;;
esac
exit 0"""
# Conforme MODO: `sai` anota o que recebeu e acaba com CODIGO; `amostra` fica 5 s no ar e marca se ninguém o derrubou;
# `segue` trata o INT (o Ctrl+C legítimo) e acaba com 7 quando o teste solta
CLAUDE_FALSO = """[ "${1:-}" = plugin ] && exit 0
case "${MODO:-sai}" in
  amostra) sleep 5; : > "$MARCAS/preso" ;;
  segue)
    trap ': > "$MARCAS/int"' INT
    : > "$MARCAS/abriu"
    for _ in {1..400}; do [ -e "$MARCAS/solta" ] && break; sleep 0.05; done
    exit 7 ;;
  *)
    : > "$MARCAS/abriu"
    env | grep -F "$STUB_TOKEN" | grep -v '^STUB_TOKEN=' | sed 's/=.*//' > "$MARCAS/com-token" || true
    exit "${CODIGO:-0}" ;;
esac"""
# a forge-copia falsa do fechar também anota qualquer variável que leve o token
COPIA_QUE_CONFERE = COPIA_FALSA.replace(
    "import os, sys, time\n",
    "import os, sys, time\n"
    "for k, v in os.environ.items():\n"
    "    if k != 'STUB_TOKEN' and os.environ.get('STUB_TOKEN') and os.environ['STUB_TOKEN'] in v:\n"
    "        open(os.environ['MARCAS'] + '/copia-com-token', 'a').write(k + '\\n')\n")
# BASH_ENV do caso da criação do claude: na linha `rc=0`, logo antes dela, dispara o sinal no grupo com atraso variável
DISPARO = """unset BASH_ENV
disparar() {
  [[ $BASH_COMMAND == rc=0 ]] || return 0
  trap - DEBUG
  ( for ((i = 0; i < ATRASO; i++)); do :; done; : > "$MARCAS/disparo"; kill -"$SINAL" -- -$$ ) &
}
trap disparar DEBUG
"""
# com o defeito, 4% das voltas ou mais prendem a sessão: 120 voltas (60 por ramo) acusam em mais de 90% por ramo e mais de 99% nos
# dois; o teto de tempo vale sob carga
VOLTAS = 120
ORCAMENTO_S = 45
# Restos raros da mesma abertura, que o atalho já tinha antes do subshell (E900.428, medido sob carga): o `claude` que sobrevive
# ao atalho (antes 62 em 813 voltas; agora de 0 em 2324 a 5 em 1396) e o laço de fundo que fica sem o EXIT (antes 10 em 813;
# agora de 2 em 1396 a 4 em 2324). Mais que isto de um deles numa rodada é defeito; o atalho que espera o claude não é tolerado.
TOLERADAS = 3
LACO = "o laço de fundo (bash e sleep)"


def sinais_no_padrao():
    """Quem roda a suíte em segundo plano entrega o INT ignorado, e o bash não o desfaz: volta ao padrão no filho."""
    for s in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
        signal.signal(s, signal.SIG_DFL)


class SinalNaAbertura(unittest.TestCase):
    def setUp(self):
        tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(tmp_dir.cleanup)
        tmp = Path(tmp_dir.name)
        home, self.marcas, falsos, ferramentas = tmp / "home", tmp / "marcas", tmp / "bin", tmp / "ferramentas"
        vigente = home / ".local/share/forge/vigente"
        for pasta in (home / "Forge", vigente / ".git", vigente / "bin", self.marcas, falsos, ferramentas, tmp / "plugin/scripts"):
            pasta.mkdir(parents=True)
        for nome in FERRAMENTAS:
            (ferramentas / nome).symlink_to(shutil.which(nome))
        self.script = tmp / "plugin/scripts/jarvis-forge"
        shutil.copy(RAIZ / "scripts" / "jarvis-forge", self.script)
        for caminho, corpo in ((falsos / "git", GIT_FALSO), (falsos / "gh", GH_FALSO), (falsos / "claude", CLAUDE_FALSO),
                               (falsos / "sleep", SLEEP_FALSO)):
            caminho.write_text(f"#!{shutil.which('bash')}\n{corpo}\n", encoding="utf-8")
            caminho.chmod(0o755)
        self.claude = falsos / "claude"
        (vigente / "bin/forge-copia").write_text(COPIA_QUE_CONFERE, encoding="utf-8")
        (vigente / "bin/forge-copia").chmod(0o755)
        (tmp / "disparo.sh").write_text(DISPARO, encoding="utf-8")
        self.disparo, self.reg_copia = tmp / "disparo.sh", tmp / "copia.log"
        self.env = sem_git_herdado(
            {k: os.environ[k] for k in ("LD_LIBRARY_PATH",) if k in os.environ}, HOME=str(home), PATH=f"{falsos}:{ferramentas}", XDG_STATE_HOME=str(tmp / "estado"), MARCAS=str(self.marcas),
            REGISTRO_COPIA=str(self.reg_copia), STUB_TOKEN=TOKEN, FORGE_BASE="0", GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull, SLEEP_REAL=shutil.which("sleep"), PIDS_DO_LACO=str(tmp / "laco.pids"))
        self.pids_do_laco, self.canos = tmp / "laco.pids", {}

    def abrir(self, **env):
        self.pids_do_laco.unlink(missing_ok=True)
        leitura, escrita = os.pipe()
        p = subprocess.Popen([shutil.which("bash"), str(self.script), "--sem-tmux"], env={**self.env, **env},
                             cwd=self.script.parent, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True, preexec_fn=sinais_no_padrao, pass_fds=(escrita,))
        os.close(escrita)
        self.canos[p.pid] = leitura
        self.addCleanup(self.encerrar, p)
        return p

    def acabou(self, p, prazo):
        """Nenhum descendente do atalho vivo: o cano herdado chegou ao fim."""
        return bool(select.select([self.canos[p.pid]], [], [], prazo)[0])

    def grupos_do_laco(self):
        grupos = set()
        for linha in self.pids_do_laco.read_text().split() if self.pids_do_laco.exists() else []:
            try:
                grupos.add(os.getpgid(int(linha)))
            except ProcessLookupError:
                pass
        return grupos

    def derrubar(self, grupos):
        for grupo in grupos - {os.getpgrp()}:
            try:
                os.killpg(grupo, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def encerrar(self, p):
        if not self.acabou(p, 0):
            self.derrubar({p.pid} | self.grupos_do_laco())
            self.acabou(p, 35)
        p.wait(timeout=10)
        os.close(self.canos.pop(p.pid))

    def esperar(self, condicao, o_que):
        fim = time.monotonic() + 20
        while not condicao():
            self.assertLess(time.monotonic(), fim, f"não aconteceu: {o_que}")
            time.sleep(0.02)

    def marcou(self, nome):
        return (self.marcas / nome).exists()

    def limpar_marcas(self):
        for marca in self.marcas.iterdir():
            marca.unlink()

    def sobra(self, p):
        """Quem sobrou do atalho: None, o laço (o cano fecha quando o grupo dele cai) ou um processo de fora do grupo dele."""
        if self.acabou(p, 10):
            return None
        self.derrubar(self.grupos_do_laco())
        return LACO if self.acabou(p, 5) else "processo fora do grupo do laço (claude, gh ou outro)"

    def sem_sobra(self, p):
        resto = self.sobra(p)
        self.assertIsNone(resto, f"sobrou {resto}")

    def fechou(self):
        return self.reg_copia.exists() and "varrer --apagar" in self.reg_copia.read_text()

    # caso 1: HUP ou TERM só no atalho, durante o gh
    def test_hup_e_term_durante_o_gh_saem_na_hora_sem_abrir_o_claude(self):
        for sinal in (signal.SIGHUP, signal.SIGTERM):
            with self.subTest(sinal.name):
                self.limpar_marcas()
                p = self.abrir(ESPERA_GH="3")
                self.esperar(lambda: self.marcou("gh"), "gh em andamento")
                p.send_signal(sinal)
                self.assertEqual(p.wait(timeout=20), -sinal)
                self.assertFalse(self.marcou("gh-fim"), "o atalho não espera o gh")
                self.sem_sobra(p)
                self.assertFalse(self.marcou("abriu"))

    # caso 2: Ctrl+C (INT no grupo) durante o gh
    def test_int_durante_o_gh_nao_abre_o_claude(self):
        p = self.abrir(ESPERA_GH="2")
        self.esperar(lambda: self.marcou("gh"), "gh em andamento")
        os.killpg(p.pid, signal.SIGINT)
        self.assertEqual(p.wait(timeout=20), -signal.SIGINT)
        self.sem_sobra(p)
        self.assertFalse(self.marcou("abriu"))

    # caso 3: por amostra. Sessão "presa" é o claude que ficou os 5 s no ar sem receber o sinal mandado ao grupo: com o
    # atalho ainda esperando por ele (o defeito) ou já morto (sessão deixada aberta)
    def test_hup_e_term_na_criacao_do_claude_nao_deixam_a_sessao_aberta(self):
        inicio, voltas, abertas, lacos = time.monotonic(), 0, [], []
        while voltas < VOLTAS and time.monotonic() - inicio < ORCAMENTO_S:
            sinal = "HUP" if voltas % 2 else "TERM"
            atraso = (voltas * 37) % 800
            token = "" if voltas % 4 > 1 else TOKEN  # os dois ramos da linha que abre o claude
            self.limpar_marcas()
            p = self.abrir(MODO="amostra", BASH_ENV=str(self.disparo), SINAL=sinal, ATRASO=str(atraso),
                           STUB_TOKEN=token)
            p.wait(timeout=20)
            onde = f"volta {voltas}, {sinal}, atraso {atraso}, token {bool(token)}"
            self.assertTrue(self.marcou("disparo"), f"o sinal foi disparado ({onde})")
            self.assertFalse(self.marcou("preso"), f"o atalho esperou o claude aberto depois do sinal ({onde})")
            resto = self.sobra(p)
            if self.marcou("preso"):  # o claude ficou os 5 s no ar depois de o atalho sair
                abertas.append(onde)
            elif resto not in (None, LACO):
                self.fail(f"sobrou {resto} ({onde})")
            if resto == LACO:
                lacos.append(onde)
            self.assertLessEqual(len(abertas), TOLERADAS, f"sobrou o claude, com o atalho já morto: {abertas}")
            self.assertLessEqual(len(lacos), TOLERADAS, f"sobrou {LACO}: {lacos}")
            voltas += 1
        if abertas or lacos:
            print(f"\nresto tolerado em {voltas} voltas: claude {abertas}; laço {lacos}", file=sys.stderr)

    # caso 5: o claude aberto trata o Ctrl+C; a sessão segue e o fim fica com a limpeza e o código dele
    def test_int_com_o_claude_aberto_segue_a_sessao_e_fecha_como_antes(self):
        p = self.abrir(MODO="segue")
        self.esperar(lambda: self.marcou("abriu"), "claude aberto")
        os.killpg(p.pid, signal.SIGINT)
        self.esperar(lambda: self.marcou("int"), "claude recebeu o INT")
        self.assertIsNone(p.poll(), "o atalho segue esperando o claude")
        (self.marcas / "solta").touch()
        self.assertEqual(p.wait(timeout=20), 7)
        self.assertTrue(self.fechou(), "a limpeza do fim roda")
        self.sem_sobra(p)

    def test_hup_e_term_no_grupo_com_o_claude_aberto_encerram_tudo(self):
        for sinal in (signal.SIGHUP, signal.SIGTERM):
            with self.subTest(sinal.name):
                self.limpar_marcas()
                p = self.abrir(MODO="segue")
                self.esperar(lambda: self.marcou("abriu"), "claude aberto")
                os.killpg(p.pid, sinal)
                self.assertEqual(p.wait(timeout=20), -sinal)
                self.sem_sobra(p)

    # limite declarado (só o atalho recebe o sinal): como antes, o atalho sai na hora, sem esperar o claude
    def test_hup_so_no_atalho_com_o_claude_aberto_nao_fica_esperando(self):
        p = self.abrir(MODO="segue")
        self.esperar(lambda: self.marcou("abriu"), "claude aberto")
        p.send_signal(signal.SIGHUP)
        self.assertEqual(p.wait(timeout=10), -signal.SIGHUP)

    def test_token_so_no_claude(self):
        p = self.abrir()
        self.assertEqual(p.wait(timeout=20), 0)
        self.assertEqual((self.marcas / "com-token").read_text().split(), ["GH_TOKEN"])
        self.assertTrue(self.fechou())
        self.assertFalse(self.marcou("copia-com-token"), "a limpeza do fim não recebe o token")
        self.sem_sobra(p)

    def test_codigo_do_claude_e_o_do_atalho_com_e_sem_token(self):
        for token in (TOKEN, ""):
            with self.subTest(token=bool(token)):
                self.reg_copia.unlink(missing_ok=True)
                p = self.abrir(CODIGO="3", STUB_TOKEN=token)
                self.assertEqual(p.wait(timeout=20), 3)
                self.assertTrue(self.fechou(), "a limpeza do fim roda mesmo com o claude saindo com erro")

    def test_claude_ausente_sai_com_127(self):
        self.claude.unlink()
        for token in (TOKEN, ""):
            with self.subTest(token=bool(token)):
                p = self.abrir(STUB_TOKEN=token)
                self.assertEqual(p.wait(timeout=20), 127)
                self.sem_sobra(p)


if __name__ == "__main__":
    unittest.main()
