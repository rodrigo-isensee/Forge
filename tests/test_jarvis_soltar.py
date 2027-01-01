"""COPIA-APAGA-AO-ENVIAR, corte A3 de docs/arquitetura/copia-apaga-ao-enviar.md: com a sessão aberta, o atalho (`scripts/jarvis`
nos projetos, `scripts/jarvis-forge` no Forge) roda a cada `FORGE_SOLTAR_S` (60 a 3600 s, padrão 600) e uma vez no fechar,
antes do `varrer --apagar`, a `forge-copia varrer --apagar --entregues` do plugin num `python3 -I`, só com a fila
`.soltar.jsonl` arquivo regular, sem link e não vazia. O laço é um só por atalho, morre no fechar, e a saída vai ao
`soltar-<projeto>.log`, nunca à tela. O que sai ou fica é da própria forge-copia (tests.test_forge_copia_varrer); aqui, o atalho.

Mundo temporário: plugin falso (cópia do script, `bin/forge-copia` falso em Python que grava cwd, argumentos, pid e se rodou
isolado), HOME com o projeto (ou o ~/Forge e a vigente), e `claude`, `sleep`, `git` (só no Forge), `tmux` e `forge-doutor`
falsos no PATH, com um `gh` falso sem login. O `sleep` falso grava o intervalo pedido e dorme 0,05 s, e o `claude` falso
espera o que o teste pede antes de sair. Ambiente sem `GIT_*`, `FORGE_*`, `GH_*`, `GITHUB_*`, `XDG_*` nem `TMUX` herdados
(AR-4). Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_soltar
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
from unittest import mock

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
from ambiente_git import sem_git_herdado  # noqa: E402
from trocar_texto import trocar  # noqa: E402

DORME = shutil.which("sleep")
# o sleep falso grava "<intervalo> <pid> <pai>" e dorme pouco (STUB_DORME, padrão 0,05 s); o claude falso sai quando STUB_ARQ tem STUB_N linhas com STUB_ALVO
SLEEP_FALSO = f'echo "$1 $$ $PPID" >> "$REGISTRO_SONO"\nexec {DORME} "${{STUB_DORME:-0.05}}"'
CLAUDE_FALSO = f"""[ "${{1:-}}" = plugin ] && exit 0
echo sessao >> "$REGISTRO_CLAUDE"
for _ in $(seq "${{STUB_VOLTAS:-300}}"); do
  [ "$(grep -c -- "${{STUB_ALVO:-.}}" "${{STUB_ARQ:-/nao-existe}}" 2>/dev/null)" -ge "${{STUB_N:-1}}" ] && break
  {DORME} 0.05
done
exit "${{STUB_CLAUDE_RC:-0}}\""""
GIT_FALSO = """case "$*" in
  *"remote get-url"*) echo https://exemplo.invalido/Forge.git ;;
  *"symbolic-ref"*) echo develop ;;
  *"rev-list --count"*) echo 0 ;;
  *"rev-parse"*) echo abc ;;
esac
exit 0"""
# a forge-copia falsa: o "--entregues" entre aspas (só no comentário) é o que o jarvis-forge procura na vigente; a 1.ª passada com STUB_SONO_1
# dorme (a passada em curso no fechar); a saída vai à stdout e à stderr para o teste ver onde ela cai. O `def retomaveis(` (M14) é
# o outro marcador que os atalhos exigem (A14). Com STUB_SONO_VARRER, o varrer do fechar dorme e grava `sonos=<antes>-><depois>`, as
# linhas do registro do sono no começo e no fim dele: o laço vivo na limpeza faz o número crescer
COPIA_FALSA = """#!/usr/bin/env python3
# p.add_argument("modo", choices=("clone", "worktree", "limpar", "varrer")); "--enviadas"; "--entregues"; def retomaveis(a, e, ag, p)
import os, sys, time
marca = os.environ["REGISTRO_COPIA"] + ".marca"
def sonos():
    try:
        with open(os.environ["REGISTRO_SONO"], encoding="utf-8") as f:
            return len(f.readlines())
    except OSError:
        return 0
antes = sonos()
if os.environ.get("STUB_SONO_VARRER") and not sys.argv[-1].endswith("entregues"):
    time.sleep(float(os.environ["STUB_SONO_VARRER"]))
with open(os.environ["REGISTRO_COPIA"], "a", encoding="utf-8") as f:
    f.write(f"{os.getcwd()}|{' '.join(sys.argv[1:])}|isolado={sys.flags.isolated}|ORIGEM|{os.getpid()}|sonos={antes}->{sonos()}\\n")
print("SAIDA-DA-COPIA", flush=True)
print("SAIDA-DA-COPIA-ERRO", file=sys.stderr, flush=True)
if sys.argv[-1].endswith("entregues") and os.environ.get("STUB_SONO_1") and not os.path.exists(marca):
    open(marca, "w").close()
    time.sleep(float(os.environ["STUB_SONO_1"]))
"""
AGENTES_FALSO = "def recusar_retomada_sem_copia(hook, autores):\n    return None\n"  # o marcador do M10 no hooks/agentes.py
ENTREGUES = "varrer --apagar --entregues"


def matar_grupo(pgid):
    try:
        os.killpg(pgid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


class Mundo:
    """o que os dois atalhos têm em comum; cada subclasse monta o seu (script, pasta da fila, cwd da ferramenta, registro)"""
    TETO_SAIDA = 30  # acima do `timeout 20` do gh no jarvis-forge: o filho que só está lento sai sozinho

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.home = self.tmp / "home"
        self.estado = self.tmp / "estado"
        bin_falso = self.tmp / "bin"
        bin_falso.mkdir()
        self.reg_copia, self.reg_sono, self.reg_claude = self.tmp / "copia.log", self.tmp / "sono.log", self.tmp / "claude.log"
        for nome, corpo in (("claude", CLAUDE_FALSO), ("sleep", SLEEP_FALSO), ("git", GIT_FALSO), ("tmux", "exit 1"),
                            ("forge-doutor", "exit 0"), ("gh", "exit 1")):  # gh sem login: o real nunca é chamado
            if nome != "git" or self.GIT_FALSO:
                self.escrever(bin_falso / nome, corpo)
        self.escrever(bin_falso / "forge-copia", trocar(COPIA_FALSA, "ORIGEM", "do-path"), bash=False)
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("FORGE_", "STUB_", "XDG_", "CLAUDE_", "GH_", "GITHUB_")) and k not in ("TMUX", "PYTHONPATH")}
        self.env = sem_git_herdado(env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(self.estado),
                                   REGISTRO_COPIA=str(self.reg_copia), REGISTRO_SONO=str(self.reg_sono),
                                   REGISTRO_CLAUDE=str(self.reg_claude), FORGE_BASE="0", GIT_CONFIG_NOSYSTEM="1",
                                   GIT_CONFIG_GLOBAL=os.devnull)
        self.montar()

    @staticmethod
    def escrever(caminho, corpo, bash=True):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(f"#!/usr/bin/env bash\n{corpo}\n" if bash else corpo, encoding="utf-8")
        caminho.chmod(0o755)

    def rodar(self, args=None, **env):
        try:
            return subprocess.run(["bash", str(self.script), *(self.ARGS if args is None else args)], env={**self.env, **env}, capture_output=True,
                                  text=True, stdin=subprocess.DEVNULL, timeout=30, cwd=self.cwd)
        except subprocess.TimeoutExpired:
            self.fail("o atalho não fechou em 30 s (o laço segurou o fechar)")

    def linhas(self, arquivo):
        return arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []

    def chamadas(self):
        return [linha.split("|") for linha in self.linhas(self.reg_copia)]

    def entregues(self):
        return [c for c in self.chamadas() if c[1] == ENTREGUES]

    def com_fila(self, texto='{"v":1}\n'):
        self.fila.parent.mkdir(parents=True, exist_ok=True)
        self.fila.write_text(texto, encoding="utf-8")

    def sonos(self):
        return [linha.split()[0] for linha in self.linhas(self.reg_sono)]

    # sem fila, vazia, por link, pasta: nem a passada de fundo nem a final chamam a ferramenta
    def test_sem_fila_vazia_link_ou_pasta_nao_chama(self):
        alvo = self.tmp / "fila-de-outro"
        alvo.write_text('{"v":1}\n', encoding="utf-8")
        casos = {"sem fila": lambda: None, "vazia": lambda: self.com_fila(""),
                 "link": lambda: (self.fila.parent.mkdir(parents=True, exist_ok=True), self.fila.symlink_to(alvo)),
                 "pasta": lambda: self.fila.mkdir(parents=True)}
        for nome, montar in casos.items():
            with self.subTest(caso=nome):
                for p in (self.fila, self.reg_copia, self.reg_sono):
                    if p.is_symlink() or p.is_file():
                        p.unlink()
                    elif p.is_dir():
                        p.rmdir()
                montar()
                r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_sono), STUB_N="3")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertGreaterEqual(self.sonos().count("60"), 3, "o laço rodou")
                self.assertEqual(self.entregues(), [])
                self.assertTrue(self.chamadas(), "o fechar de sempre rodou")

    # com linha: uma chamada por passada, da ferramenta do plugin, isolada; a final antes do varrer --apagar
    def test_fila_com_linha_chama_uma_vez_por_passada_e_a_final_antes_do_varrer(self):
        self.com_fila()
        r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_copia), STUB_ALVO=ENTREGUES, STUB_N="2")
        self.assertEqual(r.returncode, 0, r.stderr)
        chamadas = self.chamadas()
        no_fechar = [c[1] for c in chamadas if c[1] != ENTREGUES]
        self.assertTrue(no_fechar, "o fechar de sempre rodou")
        primeira = next(i for i, c in enumerate(chamadas) if c[1] != ENTREGUES)
        self.assertEqual(chamadas[primeira - 1][1], ENTREGUES, "a passada final vem logo antes do varrer --apagar")
        self.assertTrue(all(c[1] != ENTREGUES for c in chamadas[primeira:]))
        de_fundo = len(self.entregues()) - 1
        self.assertGreaterEqual(de_fundo, 2)
        self.assertLessEqual(de_fundo, self.sonos().count("60"), "no máximo uma chamada por passada")
        for c in self.entregues():
            self.assertEqual((c[0], c[2], c[3]), (str(self.cwd_ferramenta), "isolado=1", "do-plugin"), c)

    # o intervalo fora de 60 a 3600 (ou que não é inteiro) volta a 600, sem recusar a abertura
    def test_forge_soltar_s_invalido_volta_a_600(self):
        self.com_fila()
        for valor, esperado in (("abc", "600"), ("59", "600"), ("3601", "600"), ("1e3", "600"), ("", "600"),
                                ("-60", "600"), ("60", "60"), ("3600", "3600"), ("0120", "120")):
            with self.subTest(valor=valor):
                if self.reg_sono.exists():
                    self.reg_sono.unlink()
                r = self.rodar(FORGE_SOLTAR_S=valor, STUB_ARQ=str(self.reg_sono), STUB_N="1")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.sonos()[0], esperado)

    # FORGE_LIMPEZA=0: nem laço nem passada
    def test_forge_limpeza_0_nao_cria_laco(self):
        self.com_fila()
        r = self.rodar(FORGE_LIMPEZA="0", FORGE_SOLTAR_S="60", STUB_VOLTAS="10")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.sonos(), self.chamadas()), ([], []))

    # o fechar mata o laço e a passada em curso (o grupo inteiro), espera, e roda a passada final; nada sobra vivo
    def test_fechar_mata_o_laco_e_a_passada_em_curso_e_roda_a_final(self):
        self.com_fila()
        inicio = time.monotonic()
        r = self.rodar(FORGE_SOLTAR_S="60", STUB_SONO_1="20", STUB_CLAUDE_RC="7", STUB_ARQ=str(self.reg_copia),
                       STUB_ALVO=ENTREGUES, STUB_N="1")
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertLess(time.monotonic() - inicio, 15, "a passada em curso não foi morta")
        self.assertEqual(len(self.entregues()), 2, "a de fundo, morta, e a final")
        time.sleep(0.3)
        antes = (self.linhas(self.reg_sono), self.linhas(self.reg_copia))
        pids = [int(c[4]) for c in self.chamadas()] + [int(linha.split()[1]) for linha in antes[0]]
        for pid in pids:
            with self.assertRaises(ProcessLookupError, msg=f"o pid {pid} do laço sobreviveu ao fechar"):
                os.kill(pid, 0)
        time.sleep(0.3)
        self.assertEqual((self.linhas(self.reg_sono), self.linhas(self.reg_copia)), antes, "o laço seguiu depois do fechar")

    # a saída da ferramenta vai ao soltar-<projeto>.log, nunca à tela do claude
    def test_saida_no_registro_e_nao_na_tela(self):
        self.com_fila()
        r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_copia), STUB_ALVO=ENTREGUES, STUB_N="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("SAIDA-DA-COPIA", r.stdout + r.stderr)
        texto = self.registro.read_text(encoding="utf-8")
        self.assertIn("SAIDA-DA-COPIA\n", texto)
        self.assertIn("SAIDA-DA-COPIA-ERRO", texto)

    def esperar_filhos(self, cano):
        """todo filho do atalho herda a outra ponta do cano, em qualquer grupo: o fim de arquivo só vem quando o último sai"""
        prontos, _, _ = select.select([cano], [], [], self.TETO_SAIDA)
        self.assertTrue(prontos, f"um filho do atalho seguia vivo {self.TETO_SAIDA} s depois do teste")

    def abrir_em_grupo(self, **env):
        """o atalho numa sessão própria (o grupo dele, com o claude); devolve o processo e o pid do laço, já nascido"""
        cano, ponta = os.pipe()
        self.addCleanup(os.close, cano)
        self.addCleanup(self.esperar_filhos, cano)  # depois dos matar_grupo abaixo, antes de a pasta ser apagada
        try:
            p = subprocess.Popen(["bash", str(self.script), *self.ARGS], env={**self.env, "FORGE_SOLTAR_S": "60", "STUB_VOLTAS": "400",
                                 **env}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 cwd=self.cwd, start_new_session=True, pass_fds=(ponta,))
        finally:
            os.close(ponta)
        self.addCleanup(matar_grupo, p.pid)
        self.addCleanup(p.wait, 10)
        fim = time.monotonic() + 10
        while not self.linhas(self.reg_sono):
            self.assertLess(time.monotonic(), fim, "o laço não nasceu em 10 s")
            time.sleep(0.05)
        laco = int(self.linhas(self.reg_sono)[0].split()[2])
        self.addCleanup(matar_grupo, laco)
        return p, laco

    # o fim do claude para o laço antes da limpeza do fechar: o sono do laço não cresce enquanto o varrer roda
    def test_fim_do_claude_para_o_laco_antes_da_limpeza(self):
        r = self.rodar(FORGE_SOLTAR_S="60", STUB_SONO_VARRER="0.5", STUB_ARQ=str(self.reg_sono), STUB_N="2")
        self.assertEqual(r.returncode, 0, r.stderr)
        varreres = [c[5] for c in self.chamadas()]
        self.assertTrue(varreres, "o fechar de sempre rodou")
        for campo in varreres:
            antes, depois = campo.removeprefix("sonos=").split("->")
            self.assertEqual(antes, depois, f"o laço seguia vivo na limpeza do fechar: {varreres}")

    # A1 do review (sondas S1 e S2): a passada final que come o teto não deixa o varrer --apagar rodar com `timeout 0`, sem teto
    # S1 · scripts/jarvis sem a linha 180, `python3 -m unittest tests.test_jarvis_soltar tests.test_jarvis_limpa_wt tests.test_jarvis_forge_limpeza`
    # S2 · scripts/jarvis-forge sem a linha 149, os mesmos três módulos
    def test_passada_final_que_come_o_teto_corta_o_fechar(self):
        self.com_fila()
        r = self.rodar(FORGE_LIMPEZA_TETO="1", FORGE_SOLTAR_S="60", STUB_DORME="30", STUB_SONO_1="5", STUB_VOLTAS="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([c[1] for c in self.chamadas()], [ENTREGUES], "o varrer rodou depois do teto")
        self.assertIn("passou do teto de 1 s", r.stderr)

    # A2 do review (sondas S3 e S4): o atalho morto sem trap (SIGKILL no grupo dele) não deixa o laço órfão
    # S3 · scripts/jarvis:216 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos
    # S4 · scripts/jarvis-forge:175 sem ` && kill -0 $$ 2>/dev/null`, os mesmos três módulos
    def test_atalho_morto_sem_trap_o_laco_sai_na_volta_seguinte(self):
        p, _ = self.abrir_em_grupo()
        os.killpg(p.pid, signal.SIGKILL)
        p.wait(10)
        time.sleep(0.5)  # a volta em curso termina; a seguinte acha o atalho morto
        antes = len(self.linhas(self.reg_sono))
        time.sleep(0.5)
        self.assertEqual(len(self.linhas(self.reg_sono)), antes, "o laço sobreviveu ao atalho morto")

    # o sinal no atalho (terminal fechado) passa pelo trap EXIT, que mata o laço no meio do sono, sem esperar a volta
    def test_sinal_no_atalho_o_trap_mata_o_laco(self):
        p, laco = self.abrir_em_grupo(STUB_DORME="30")
        # o sinal que chega antes de o claude abrir só é tratado quando ele sai: a espera fica aqui, e não no abrir_em_grupo,
        # porque em LimpezaDaPasta o gh falso segura a abertura do claude
        fim = time.monotonic() + 10
        while not self.linhas(self.reg_claude):
            self.assertLess(time.monotonic(), fim, "o claude não abriu em 10 s")
            time.sleep(0.02)
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(10)
        with self.assertRaises(ProcessLookupError, msg="o laço seguiu no sono depois do atalho"):
            os.kill(laco, 0)  # o trap espera o laço (wait): morto e colhido antes de o atalho sair

    # A14 (segurança A1): sem o marcador do M14 na forge-copia ou do M10 no hooks/agentes.py, nem a passada de fundo nem a final
    def test_sem_os_marcadores_da_retomada_nao_chama(self):
        copia, agentes = self.raiz_ferramenta / "bin" / "forge-copia", self.raiz_ferramenta / "hooks" / "agentes.py"
        originais = {copia: copia.read_text(encoding="utf-8"), agentes: AGENTES_FALSO}
        casos = {"forge-copia sem retomaveis": (copia, "def retomaveis("),
                 "agentes.py sem recusar_retomada_sem_copia": (agentes, "def recusar_retomada_sem_copia("),
                 "sem agentes.py": (agentes, None)}
        self.com_fila()
        for nome, (arquivo, marcador) in casos.items():
            with self.subTest(caso=nome):
                for caminho, texto in originais.items():
                    caminho.write_text(texto, encoding="utf-8")
                for p in (self.reg_copia, self.reg_sono):
                    p.unlink(missing_ok=True)
                if marcador is None:
                    arquivo.unlink()
                else:
                    arquivo.write_text(trocar(originais[arquivo], marcador, "def outra("), encoding="utf-8")
                r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_sono), STUB_N="3")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertGreaterEqual(self.sonos().count("60"), 3, "o laço rodou")
                self.assertEqual(self.entregues(), [])
                self.assertTrue(self.chamadas(), "o fechar de sempre rodou")


class Projeto(Mundo, unittest.TestCase):
    GIT_FALSO = False
    ARGS = ("--sem-tmux", "proj")

    def montar(self):
        self.plugin = self.tmp / "plugin"
        self.script = self.plugin / "scripts" / "jarvis"
        self.script.parent.mkdir(parents=True)
        shutil.copy(RAIZ / "scripts" / "jarvis", self.script)
        self.escrever(self.plugin / "bin" / "forge-copia", trocar(COPIA_FALSA, "ORIGEM", "do-plugin"), bash=False)
        self.escrever(self.plugin / "hooks" / "agentes.py", AGENTES_FALSO, bash=False)
        self.raiz_ferramenta = self.plugin
        projeto = self.home / "proj"
        (projeto / ".forge" / "wt").mkdir(parents=True)
        (projeto / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")
        self.escrever(projeto / "bin" / "forge-copia", trocar(COPIA_FALSA, "ORIGEM", "do-projeto"), bash=False)
        subprocess.run(["git", "init", "-q", str(projeto)], env=self.env, check=True, capture_output=True, timeout=30)
        self.cwd, self.cwd_ferramenta = self.home, projeto
        self.fila = projeto / ".forge" / "wt" / ".soltar.jsonl"
        self.registro = self.estado / "forge" / "soltar-proj.log"

    # o laço é um só por atalho: as reaberturas do LACO-SUPERVISOR não abrem outro (todo sono do laço tem o mesmo pai)
    def test_um_laco_so_atravessa_as_reaberturas(self):
        self.com_fila()
        r = self.rodar(("proj",), TMUX="falso", FORGE_JARVIS_ESPERA_TESTE="0", FORGE_SOLTAR_S="60", STUB_CLAUDE_RC="137",
                       STUB_ARQ=str(self.reg_sono), STUB_ALVO="^60 ", STUB_N="3")
        self.assertEqual(r.returncode, 137, r.stderr)
        self.assertEqual(len(self.linhas(self.reg_claude)), 4, "abriu e reabriu 3 vezes")
        pais = {linha.split()[2] for linha in self.linhas(self.reg_sono) if linha.split()[0] == "60"}
        self.assertEqual(len(pais), 1, self.linhas(self.reg_sono))


class Forge(Mundo, unittest.TestCase):
    GIT_FALSO = True
    ARGS = ("--sem-tmux",)

    def montar(self):
        forge = self.home / "Forge"
        forge.mkdir(parents=True)
        self.escrever(forge / "bin" / "forge-copia", trocar(COPIA_FALSA, "ORIGEM", "do-projeto"), bash=False)
        vigente = self.home / ".local/share/forge/vigente"
        (vigente / ".git").mkdir(parents=True)
        self.escrever(vigente / "bin" / "forge-copia", trocar(COPIA_FALSA, "ORIGEM", "do-plugin"), bash=False)
        self.escrever(vigente / "hooks" / "agentes.py", AGENTES_FALSO, bash=False)
        self.raiz_ferramenta = vigente
        self.script = RAIZ / "scripts" / "jarvis-forge"
        self.vigente_copia = vigente / "bin" / "forge-copia"
        self.cwd, self.cwd_ferramenta = self.tmp, forge
        self.fila = self.home / ".forge-contrib" / "wt" / ".soltar.jsonl"
        self.registro = self.estado / "forge" / "soltar-forge.log"

    # vigente antiga, sem o modo --entregues: nem passada de fundo nem final (o fechar de sempre segue)
    def test_vigente_sem_o_modo_nao_chama(self):
        self.vigente_copia.write_text(trocar(self.vigente_copia.read_text(encoding="utf-8"), '; "--entregues"', ""), encoding="utf-8")
        self.com_fila()
        r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_sono), STUB_N="3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(self.sonos().count("60"), 3, "o laço rodou")
        self.assertEqual(self.entregues(), [])
        self.assertTrue(self.chamadas(), "o fechar de sempre rodou")


class SemCredencialDeQuemRoda(unittest.TestCase):  # TESTE-SOLTAR-USA-GH-REAL (v052)
    def test_nao_herda_a_credencial_nem_chama_o_gh_de_quem_roda(self):
        fora = tempfile.TemporaryDirectory()
        self.addCleanup(fora.cleanup)
        chamado = Path(fora.name) / "gh.log"
        Mundo.escrever(Path(fora.name) / "gh", f'echo "$*" >> "{chamado}"\nexit 1')

        class Caso(Forge):
            def runTest(self):
                r = self.rodar(FORGE_SOLTAR_S="60", STUB_ARQ=str(self.reg_sono))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("ignorei o GH_TOKEN", r.stderr)
                self.assertIn("não consegui ler um token válido do gh", r.stderr, "o atalho passou pela leitura do gh")
                self.assertEqual([k for k in self.env if k.startswith(("GH_", "GITHUB_"))], [])

        caso, resultado = Caso(), unittest.TestResult()
        with mock.patch.dict(os.environ, {"PATH": f"{fora.name}:{os.environ['PATH']}", "GH_TOKEN": "de-mentira", "GITHUB_TOKEN": "de-mentira"}):
            caso.run(resultado)
        self.assertEqual((resultado.testsRun, resultado.errors + resultado.failures), (1, []))
        self.assertFalse(chamado.exists(), "o gh de quem roda foi chamado")


class LimpezaDaPasta(unittest.TestCase):
    """O `timeout 20 gh auth token` do jarvis-forge fica num grupo próprio: o sinal no grupo do atalho não o alcança, e o gh
    órfão grava em XDG_STATE_HOME enquanto a pasta temporária é apagada (Errno 39 no run 50989443285)."""

    def rodar_caso(self, gh, teto):
        """roda à parte um caso do Forge que sinaliza o atalho com o gh falso no meio; devolve o resultado, a pasta e o registro do gh"""
        fora = tempfile.TemporaryDirectory()
        self.addCleanup(fora.cleanup)
        registro = Path(fora.name) / "gh.log"

        class Caso(Forge):
            TETO_SAIDA = teto

            def runTest(self):
                self.escrever(self.tmp / "bin" / "gh", f'echo "comecou $$" >> "{registro}"\n{gh}\necho acabou >> "{registro}"')
                p, _ = self.abrir_em_grupo()
                fim = time.monotonic() + 10
                while not self.linhas(registro):
                    self.assertLess(time.monotonic(), fim, "o gh não nasceu em 10 s")
                    time.sleep(0.02)
                os.killpg(p.pid, signal.SIGTERM)
                p.wait(10)

        caso, resultado = Caso(), unittest.TestResult()
        caso.run(resultado)
        return resultado, caso.tmp, registro.read_text(encoding="utf-8").splitlines()

    # o filho que ainda grava: a limpeza só apaga a pasta depois de ele sair, e nada renasce nela
    def test_a_limpeza_espera_o_filho_que_ainda_grava(self):
        grava = f'for i in $(seq 40); do mkdir -p "$XDG_STATE_HOME/gh"; echo x > "$XDG_STATE_HOME/gh/f$i"; {DORME} 0.01; done'
        resultado, pasta, gh = self.rodar_caso(grava, teto=30)
        self.assertEqual(resultado.errors + resultado.failures, [])
        self.assertEqual(gh[1:], ["acabou"], "a pasta foi apagada com o filho ainda gravando")
        self.assertFalse(pasta.exists(), "a pasta renasceu depois da limpeza")

    # o filho que não sai derruba o teste: a espera tem teto e reprova, não trava nem passa calada
    def test_o_filho_que_nao_sai_derruba_o_teste(self):
        resultado, _, gh = self.rodar_caso(f"exec {DORME} 60", teto=0.5)
        os.kill(int(gh[0].split()[1]), signal.SIGKILL)  # o gh falso deste teste, que ainda dormia
        self.assertEqual((len(resultado.failures), resultado.errors), (1, []))
        self.assertIn("um filho do atalho seguia vivo", resultado.failures[0][1])


if __name__ == "__main__":
    unittest.main()
