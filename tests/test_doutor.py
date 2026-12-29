"""Primeiro uso (F3): `forge doutor` e o hook `doutor` (ADR 0003), com HOME, git e `gh` falsos, sem rede.

O projeto de partida está em ordem; cada teste estraga uma coisa e confere o aviso em linguagem simples.
"""
import contextlib
import json
import os
import pty
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import SINAIS_DE_CUSTO, remoto_sem_manutencao, sem_manutencao  # noqa: E402
import apoio_versao_defasada as ap  # noqa: E402
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DOUTOR = RAIZ / "bin" / "forge-doutor"
HOOK = RAIZ / "hooks" / "doutor.py"
VERSAO = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
HOJE = "2026-10-13"

# `gh` falso: registra o argv e responde por endpoint. Por padrão as três branches estão protegidas; um teste troca a resposta gravando
# `gh-<nome>` (o texto; vai ao stdout se a saída é 0, senão ao stderr) e `gh-<nome>.rc` (o código), com nome `repo`, `regras-<branch>` ou `protecao-<branch>`.
GH_FALSO = r"""#!/usr/bin/env bash
echo "$*" >> "@LOG@"
H="@HOME@"
[ -e "$H/gh-sem-login" ] && { echo "not logged in" >&2; exit 1; }
responder() {  # nome, stdout padrão, código padrão, stderr padrão
  if [ -e "$H/gh-$1" ]; then
    rc=0; [ -e "$H/gh-$1.rc" ] && rc=$(cat "$H/gh-$1.rc")
    if [ "$rc" = 0 ]; then cat "$H/gh-$1"; else cat "$H/gh-$1" >&2; fi
    exit "$rc"
  fi
  [ -n "$4" ] && echo "$4" >&2
  printf '%s' "$2"; exit "$3"
}
if [ "$1 $2" = "auth status" ]; then
  responder auth '' 0
fi
if [ "$1 $2" = "repo view" ]; then
  responder repo '{"nameWithOwner":"dono/proj","url":"https://github.com/dono/proj"}' 0
fi
ep=""; for a in "$@"; do case "$a" in repos/*) ep="$a";; esac; done
case "$ep" in
  */rules/branches/*) responder "regras-${ep##*/}" '[{"type":"pull_request"},{"type":"required_status_checks"}]' 0 ;;
  */branches/*/protection) b="${ep%/protection}"; responder "protecao-${b##*/}" '' 1 "gh: Branch not protected (HTTP 404)" ;;
esac
exit 0
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="doutor-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.bin = self.tmp / "bin"
        self.home.mkdir()
        self.bin.mkdir()
        self.gh_log = self.tmp / "gh.log"
        (self.bin / "gh").write_text(GH_FALSO.replace("@LOG@", str(self.gh_log)).replace("@HOME@", str(self.home)), encoding="utf-8")
        (self.bin / "gh").chmod(0o755)
        self.gitconfig = self.home / "gitconfig"
        self.gitconfig.write_text("[user]\n\tname = Pessoa Teste\n\temail = pessoa@exemplo.test\n", encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_PROJECT_DIR"
                    and k not in SINAIS_DE_CUSTO}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.gitconfig),
                        PATH=f"{self.bin}:{os.environ['PATH']}", FORGE_HOJE=HOJE, FORGE_VERIFICAR_VERSAO="0")
        self.env.pop("XDG_STATE_HOME", None)
        self.env.pop("CLAUDE_ENV_FILE", None)  # E18.1: o arquivo de ambiente da sessão de quem roda os testes nunca é tocado
        self.env = sem_manutencao(self.env)
        self.remoto = self.tmp / "remoto.git"
        self.proj = self.tmp / "proj"
        self.git("init", "-q", "--bare", "-b", "main", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        self.git("clone", "-q", str(self.remoto), str(self.proj), cwd=self.tmp)
        self.escrever(".forge/versao", VERSAO + "\n")
        self.escrever(".claude/settings.json", json.dumps({"agent": "forge:jarvis", "enabledPlugins": {"forge@forge": True}}))
        self.escrever(".githooks/pre-push", "#!/bin/sh\nexit 0\n")
        (self.proj / ".githooks" / "pre-push").chmod(0o755)
        self.escrever(".gitignore", ".forge/run/\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: inicio")
        self.git("push", "-q", "origin", "main")
        for ramo in ("develop", "homolog"):
            self.git("branch", ramo)
            self.git("push", "-q", "origin", ramo)
        self.git("config", "core.hooksPath", ".githooks")
        self.escrever_home(".claude/plugins/installed_plugins.json",
                           json.dumps({"version": 2, "plugins": {"forge@forge": [{"scope": "user", "version": VERSAO}]}}))
        self.escrever_home(".claude/settings.json", json.dumps({"sandbox": {"enabled": True}}))

    def git(self, *args, cwd=None):
        r = subprocess.run(["git", *args], cwd=cwd or self.proj, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escrever(self, rel, texto):
        arq = self.proj / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def escrever_home(self, rel, texto):
        arq = self.home / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def doutor(self, *args, cwd=None, env=None):
        return subprocess.run([sys.executable, str(DOUTOR), *args], env=env or self.env, cwd=cwd or self.proj,
                              capture_output=True, text=True, timeout=60)

    def doutor_tty(self, resposta, *args):
        """Roda o doutor num terminal de verdade (pty), respondendo `resposta` à pergunta."""
        mestre, escravo = pty.openpty()
        os.write(mestre, resposta.encode())
        p = subprocess.Popen([sys.executable, str(DOUTOR), *args], env=self.env, cwd=self.proj, stdin=escravo,
                             stdout=escravo, stderr=escravo, close_fds=True)
        os.close(escravo)
        saida = b""
        limite = time.time() + 30
        while time.time() < limite:
            try:
                bloco = os.read(mestre, 4096)
            except OSError:
                break
            if not bloco:
                break
            saida += bloco
        p.wait(timeout=30)
        os.close(mestre)
        return p.returncode, saida.decode("utf-8", "replace")


class Diagnostico(Base):
    def test_tudo_em_ordem_fica_em_silencio(self):
        for args in ((), ("--rapido",)):
            r = self.doutor(*args)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), args)

    def test_detalhado_diz_que_esta_tudo_bem_em_uma_linha(self):
        r = self.doutor("-v")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertIn(VERSAO, r.stdout)

    def test_fora_de_projeto_do_forge_nao_diz_nada(self):
        fora = self.tmp / "fora"
        fora.mkdir()
        r = self.doutor(cwd=fora)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_plugin_nao_instalado(self):
        (self.home / ".claude/plugins/installed_plugins.json").write_text('{"plugins": {}}', encoding="utf-8")
        self.escrever(".claude/settings.json", json.dumps({"agent": "forge:jarvis"}))
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("plugin do Forge não está instalado", r.stdout)

    def test_projeto_sem_versao(self):
        (self.proj / ".forge/versao").unlink()
        r = self.doutor(cwd=self.proj)  # sem .forge/versao não é projeto do Forge: nada a dizer
        self.assertEqual(r.stdout, "")
        self.escrever(".forge/versao", "lixo\n")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn(".forge/versao", r.stdout)

    def test_projeto_na_versao_antiga_manda_atualizar_o_projeto(self):
        self.escrever(".forge/versao", "0.0.1\n")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("0.0.1", r.stdout)
        self.assertIn("forge-upgrade", r.stdout)

    def test_projeto_na_versao_mais_nova_que_o_plugin(self):
        self.escrever(".forge/versao", "99.0.0\n")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("99.0.0", r.stdout)
        self.assertIn("plugin", r.stdout)

    def test_hooks_do_git_desligados(self):
        self.git("config", "--unset", "core.hooksPath")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("proteção do git", r.stdout)

    def test_hook_do_git_sem_permissao_de_execucao(self):
        (self.proj / ".githooks/pre-push").chmod(0o644)
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("pre-push", r.stdout)

    def test_gh_sem_login_so_no_modo_completo(self):
        (self.home / "gh-sem-login").write_text("", encoding="utf-8")
        self.assertEqual(self.doutor("--rapido").stdout, "")
        self.assertFalse(self.gh_log.exists() and self.gh_log.read_text(), "o modo rápido não chama o gh")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("gh auth login", r.stdout)

    def escopos(self, linha):
        (self.home / "gh-auth").write_text("github.com\n  ✓ Logged in to github.com account pessoa (keyring)\n" + linha + "\n",
                                           encoding="utf-8")

    def test_gh_sem_escopo_workflow_diz_como_corrigir(self):
        self.escopos("  - Token scopes: 'gist', 'read:org', 'repo'")
        self.assertEqual(self.doutor("--rapido").stdout, "", "o modo rápido não chama o gh")
        r = self.doutor()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("não tem a permissão `workflow`", r.stdout)
        self.assertIn("gh auth refresh -h github.com -s repo,workflow", r.stdout)

    def test_gh_sem_repo_nem_workflow(self):
        self.escopos("  - Token scopes: 'gist', 'read:org'")
        r = self.doutor()
        self.assertIn("não tem a permissão `repo` nem a `workflow`", r.stdout)

    def test_gh_com_os_escopos_ou_sem_a_linha_fica_em_silencio(self):
        for linha in ("  - Token scopes: 'gist', 'read:org', 'repo', 'workflow'", "  - Token: gho_****"):
            with self.subTest(linha=linha):
                self.escopos(linha)
                r = self.doutor()
                self.assertNotIn("permissão", r.stdout)

    def test_gh_ausente(self):
        sem_gh = self.tmp / "sem-gh"
        sem_gh.mkdir()
        for nome in ("git", "python3"):
            (sem_gh / nome).symlink_to(shutil.which(nome))
        env = {**self.env, "PATH": str(sem_gh)}
        r = self.doutor(env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("gh", r.stdout)
        self.assertIn("instale", r.stdout)

    def test_identidade_do_git(self):
        self.gitconfig.write_text("", encoding="utf-8")
        r = self.doutor("--rapido")
        self.assertEqual(r.returncode, 1)
        self.assertIn("nome", r.stdout)
        self.assertIn("e-mail", r.stdout)
        self.assertIn("git config --global user.name", r.stdout)

    def test_settings_sem_o_jarvis(self):
        self.escrever(".claude/settings.json", json.dumps({"enabledPlugins": {"forge@forge": True}}))
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Jarvis", r.stdout)

    def test_settings_ausente_ou_invalido(self):
        self.escrever(".claude/settings.json", "{ quebrado")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn(".claude/settings.json", r.stdout)
        self.assertEqual((self.proj / ".claude/settings.json").read_text(encoding="utf-8"), "{ quebrado")

    def test_sandbox_desligado(self):
        self.escrever_home(".claude/settings.json", "{}")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("sandbox", r.stdout)
        self.assertIn("/sandbox", r.stdout)

    def test_sandbox_ligado_no_projeto_basta(self):
        self.escrever_home(".claude/settings.json", "{}")
        self.escrever(".claude/settings.json", json.dumps({"agent": "forge:jarvis", "sandbox": {"enabled": True},
                                                           "enabledPlugins": {"forge@forge": True}}))
        self.assertEqual(self.doutor().stdout, "")

    def test_falta_a_branch_homolog(self):
        self.git("branch", "-D", "homolog")
        self.git("push", "-q", "origin", "--delete", "homolog")
        self.git("update-ref", "-d", "refs/remotes/origin/homolog")
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("homolog", r.stdout)
        self.assertNotIn("develop", r.stdout)

    def test_varios_problemas_viram_lista_com_cabecalho(self):
        self.git("config", "--unset", "core.hooksPath")
        self.escrever(".forge/versao", "0.0.1\n")
        r = self.doutor()
        linhas = r.stdout.strip().splitlines()
        self.assertIn("2", linhas[0])
        self.assertEqual(len([x for x in linhas if x.startswith("- ")]), 2)

    def test_linguagem_simples_sem_jargao_de_codigo(self):
        self.git("config", "--unset", "core.hooksPath")
        self.assertNotIn("Traceback", self.doutor().stdout + self.doutor().stderr)

    def test_modo_rapido_nao_usa_rede(self):
        self.git("config", "--unset", "core.hooksPath")
        self.doutor("--rapido")
        self.assertFalse(self.gh_log.exists() and self.gh_log.read_text())


class PythonMinimo(Base):
    """E21 da 0.75: o doutor avisa Python abaixo do mínimo, e o mínimo é o que o CI prova e o README declara."""

    def doutor_em(self, versao):
        """Roda o doutor com `sys.version_info` simulado em `versao` (o resto do Python é o de verdade)."""
        codigo = (f"import runpy, sys; sys.version_info = {versao!r}; sys.argv = [{str(DOUTOR)!r}, '--rapido']; "
                  f"runpy.run_path({str(DOUTOR)!r}, run_name='__main__')")
        return subprocess.run([sys.executable, "-I", "-c", codigo], env=self.env, cwd=self.proj,
                              capture_output=True, text=True, timeout=60)

    def minimo(self):
        from importlib.machinery import SourceFileLoader
        from importlib.util import module_from_spec, spec_from_loader
        spec = spec_from_loader("forge_doutor", SourceFileLoader("forge_doutor", str(DOUTOR)))
        modulo = module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo.PYTHON_MINIMO

    def test_python_abaixo_do_minimo_avisa(self):
        r = self.doutor_em((3, 11, 9, "final", 0))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("Python 3.11 abaixo do mínimo 3.12 do Forge", r.stdout)

    def test_python_no_minimo_fica_em_silencio(self):
        r = self.doutor_em((3, 12, 0, "final", 0))
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_minimo_e_o_menor_python_do_ci(self):
        versoes = set()
        for arquivo in (RAIZ / ".github/workflows/ci.yml", RAIZ / ".github/workflows/release.yml"):
            texto = arquivo.read_text(encoding="utf-8")
            versoes.update(tuple(int(n) for n in v.split(".")) for v in re.findall(r'python-version:\s*"(\d+\.\d+)"', texto))
        self.assertGreaterEqual(len(versoes), 2)  # 3.12 e 3.14: a leitura achou as baterias
        self.assertEqual(self.minimo(), min(versoes))

    def test_readme_declara_o_minimo(self):
        x, y = self.minimo()
        self.assertIn(f"Python {x}.{y} ou mais novo", (RAIZ / "README.md").read_text(encoding="utf-8"))


class Conserto(Base):
    def estrago(self):
        self.git("config", "--unset", "core.hooksPath")
        (self.proj / ".githooks/pre-push").chmod(0o644)

    def test_sem_terminal_nao_conserta_e_explica(self):
        self.estrago()
        r = self.doutor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("forge doutor", r.stdout)
        self.assertNotEqual(subprocess.run(["git", "config", "core.hooksPath"], cwd=self.proj, env=self.env,
                                           capture_output=True, text=True).stdout.strip(), ".githooks")
        self.assertFalse((self.proj / ".githooks/pre-push").stat().st_mode & 0o111)

    def test_rapido_nunca_conserta_nem_pergunta(self):
        self.estrago()
        codigo, saida = self.doutor_tty("s\n", "--rapido")
        self.assertEqual(codigo, 1)
        self.assertNotIn("[s/N]", saida)
        self.assertEqual(subprocess.run(["git", "config", "core.hooksPath"], cwd=self.proj, env=self.env,
                                        capture_output=True, text=True).stdout.strip(), "")

    def test_com_terminal_e_sim_conserta_as_protecoes_do_git(self):
        self.estrago()
        codigo, saida = self.doutor_tty("s\n")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(self.git("config", "core.hooksPath"), ".githooks")
        self.assertTrue((self.proj / ".githooks/pre-push").stat().st_mode & 0o100)
        self.assertEqual(self.doutor().stdout, "")  # idempotente: depois, silêncio

    def test_conserto_guarda_e_cita_o_core_hookspath_anterior(self):
        self.git("config", "core.hooksPath", "/outro/gerenciador")  # repositório temporário do teste
        codigo, saida = self.doutor_tty("s\n")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("/outro/gerenciador", saida)
        self.assertEqual(self.git("config", "core.hooksPath"), ".githooks")
        guardado = list(Path(self.home).rglob("core.hooksPath"))
        self.assertEqual([g.read_text().strip() for g in guardado], ["/outro/gerenciador"])

    def test_segundo_conserto_nao_sobrescreve_o_backup_com_githooks(self):
        self.git("config", "core.hooksPath", "/outro/gerenciador")
        self.assertEqual(self.doutor_tty("s\n")[0], 0)
        (self.proj / ".githooks/pre-push").chmod(0o644)  # agora só a permissão está errada; core.hooksPath já é .githooks
        self.assertEqual(self.doutor_tty("s\n")[0], 0)
        guardado = list(Path(self.home).rglob("core.hooksPath"))
        self.assertEqual([g.read_text().strip() for g in guardado], ["/outro/gerenciador"])

    def test_com_terminal_e_nao_nada_muda(self):
        self.estrago()
        codigo, saida = self.doutor_tty("n\n")
        self.assertEqual(codigo, 1, saida)
        self.assertEqual(subprocess.run(["git", "config", "core.hooksPath"], cwd=self.proj, env=self.env,
                                        capture_output=True, text=True).stdout.strip(), "")

    def test_enter_sozinho_conta_como_nao(self):
        self.estrago()
        codigo, _ = self.doutor_tty("\n")
        self.assertEqual(codigo, 1)
        self.assertFalse((self.proj / ".githooks/pre-push").stat().st_mode & 0o111)

    def test_restaura_o_jarvis_no_settings_com_copia_de_seguranca(self):
        antes = {"enabledPlugins": {"forge@forge": True}, "permissions": {"deny": ["Read(./.env)"]}}
        self.escrever(".claude/settings.json", json.dumps(antes))
        codigo, saida = self.doutor_tty("s\n")
        self.assertEqual(codigo, 0, saida)
        depois = json.loads((self.proj / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(depois["agent"], "forge:jarvis")
        self.assertEqual(depois["permissions"], antes["permissions"], "o resto do arquivo fica como estava")
        copias = list((self.home / ".local/state/forge/backup").rglob("settings.json"))
        self.assertEqual(len(copias), 1, saida)
        self.assertEqual(json.loads(copias[0].read_text(encoding="utf-8")), antes)
        self.assertIn("backup", saida.lower() + "backup")

    def test_settings_invalido_nao_e_consertado(self):
        self.escrever(".claude/settings.json", "{ quebrado")
        codigo, _ = self.doutor_tty("s\n")
        self.assertEqual(codigo, 1)
        self.assertEqual((self.proj / ".claude/settings.json").read_text(encoding="utf-8"), "{ quebrado")

    def test_cria_a_branch_local_que_so_existe_no_remoto(self):
        self.git("branch", "-D", "homolog")
        codigo, saida = self.doutor_tty("s\n")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("homolog", self.git("branch", "--list", "homolog"))
        self.assertEqual(self.git("rev-parse", "homolog"), self.git("rev-parse", "origin/homolog"))

    def test_o_que_nao_e_seguro_continua_na_lista(self):
        self.estrago()
        (self.home / "gh-sem-login").write_text("", encoding="utf-8")
        codigo, saida = self.doutor_tty("s\n")
        self.assertEqual(codigo, 1)
        self.assertIn("gh auth login", saida)
        self.assertEqual(self.git("config", "core.hooksPath"), ".githooks")

    def test_o_doutor_nao_usa_comandos_destrutivos(self):
        texto = DOUTOR.read_text(encoding="utf-8")
        for proibido in ("--force", "--no-verify", "reset --hard", "clean -f", "push"):
            self.assertNotIn(proibido, texto)


class HookDoutor(Base):
    def hook(self, evento, extra=None):
        entrada = {"hook_event_name": evento, "session_id": "s1", "cwd": str(self.proj), **(extra or {})}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(entrada), env=self.env, cwd=self.proj,
                              capture_output=True, text=True, timeout=30)

    def cache(self):
        arq = self.proj / ".forge/run/doutor"
        return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None

    def estrago(self):
        self.git("config", "--unset", "core.hooksPath")

    def test_ao_abrir_e_silencioso_mesmo_com_problema_e_grava_a_data(self):
        self.estrago()
        r = self.hook("SessionStart", {"source": "startup"})
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), "SessionStart não escreve (ADR 0003)")
        self.assertEqual(self.cache()["data"], HOJE)
        self.assertEqual(len(self.cache()["problemas"]), 1)

    def test_tudo_bem_nao_diz_nada_em_nenhum_evento(self):
        for evento in ("SessionStart", "Stop", "Stop"):
            r = self.hook(evento)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), evento)
        self.assertEqual(self.cache()["problemas"], [])

    def test_problema_vira_uma_linha_so_para_o_usuario_e_so_uma_vez(self):
        self.estrago()
        self.hook("SessionStart", {"source": "startup"})
        r = self.hook("Stop")
        saida = json.loads(r.stdout)
        self.assertEqual(list(saida), ["systemMessage"], "nunca additionalContext (ADR 0003)")
        self.assertNotIn("\n", saida["systemMessage"])
        self.assertLessEqual(len(saida["systemMessage"]), 200)
        self.assertTrue(saida["systemMessage"].startswith("Forge doutor: "))
        self.assertIn("forge doutor", saida["systemMessage"])
        self.assertEqual(self.hook("Stop").stdout, "", "já avisado hoje")

    def test_resume_e_compact_nao_reabrem_o_aviso_do_dia(self):
        self.estrago()
        self.hook("SessionStart", {"source": "startup"})
        self.assertNotEqual(self.hook("Stop").stdout, "")
        for origem in ("resume", "compact", "clear"):
            self.hook("SessionStart", {"source": origem})
            self.assertEqual(self.hook("Stop").stdout, "", origem)
        self.assertTrue(self.cache()["avisado"])

    def test_problema_novo_no_mesmo_dia_avisa_de_novo(self):
        self.estrago()
        self.hook("SessionStart", {"source": "startup"})
        self.hook("Stop")
        self.gitconfig.write_text("", encoding="utf-8")  # some a identidade do git: problema novo
        self.hook("SessionStart", {"source": "resume"})
        self.assertNotEqual(self.hook("Stop").stdout, "")

    def test_uma_vez_por_dia_o_cache_da_data_vale(self):
        self.hook("SessionStart", {"source": "startup"})  # hoje, tudo bem
        self.estrago()  # estraga depois: o cache de hoje manda, não reexamina
        self.assertEqual(self.hook("Stop").stdout, "")
        self.assertEqual(self.cache()["problemas"], [])

    def test_dia_novo_reexamina_e_avisa(self):
        self.hook("SessionStart", {"source": "startup"})
        self.estrago()
        (self.proj / ".forge/run/doutor").write_text(json.dumps({"data": "2026-10-12", "problemas": [], "avisado": False}),
                                                      encoding="utf-8")
        r = self.hook("Stop")
        self.assertIn("systemMessage", json.loads(r.stdout))
        self.assertEqual(self.cache()["data"], HOJE)
        self.assertEqual(self.hook("Stop").stdout, "")

    def test_cache_corrompido_reexamina(self):
        self.estrago()
        (self.proj / ".forge/run").mkdir(parents=True, exist_ok=True)
        (self.proj / ".forge/run/doutor").write_text("{", encoding="utf-8")
        self.assertIn("systemMessage", json.loads(self.hook("Stop").stdout))

    def test_fora_de_projeto_do_forge_nao_age(self):
        (self.proj / ".forge/versao").unlink()
        r = self.hook("SessionStart", {"source": "startup"})
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertFalse((self.proj / ".forge/run").exists())

    def test_o_hook_nao_chama_gh_nem_a_rede(self):
        (self.home / "gh-sem-login").write_text("", encoding="utf-8")
        self.hook("SessionStart", {"source": "startup"})
        self.assertEqual(self.hook("Stop").stdout, "")
        self.assertFalse(self.gh_log.exists() and self.gh_log.read_text())

    def test_hook_desligado_na_config(self):
        self.estrago()
        self.escrever(".forge/config.json", json.dumps({"hooks_desligados": ["doutor"]}))
        self.assertEqual(self.hook("Stop").stdout, "")

    def test_erro_interno_libera_e_registra(self):
        self.escrever(".forge/config.json", "{")
        r = self.hook("Stop")
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertIn("doutor JSONDecodeError", (self.proj / ".forge/run/erros.log").read_text(encoding="utf-8"))

    def test_abrir_em_menos_de_cem_ms_em_media(self):
        """O `Stop` com o cache de hoje só lê o arquivo: o custo próprio do hook (CPU dele e dos filhos, menos a subida
        do interpretador medida na mesma execução) fica abaixo de 0,25 s em média. Era 0,3 s de relógio, que a máquina
        carregada passava sem o hook mudar (P3 da 0.43.1): o relógio de um `python3` vazio vai de 0,09 a 0,39 s com
        carga, a CPU fica em 0,03 s; a do hook, em 0,10 s. O hook que espera a rede não gasta CPU: quem o pega é
        `test_o_hook_nao_chama_gh_nem_a_rede`."""
        self.hook("SessionStart", {"source": "startup"})
        vazio = self.cpu_media_dos_filhos(lambda: subprocess.run(
            [sys.executable, "-c", "import json, sys; json.load(sys.stdin)"], input="{}", env=self.env, cwd=self.proj,
            capture_output=True, text=True, timeout=30))
        hook = self.cpu_media_dos_filhos(lambda: self.hook("Stop"))  # com o cache de hoje: só lê o arquivo
        self.assertLess(hook - vazio, 0.25, f"CPU média: hook {hook:.3f} s, interpretador vazio {vazio:.3f} s")

    @staticmethod
    def cpu_media_dos_filhos(rodar, vezes=5):
        """Segundos de CPU (usuário + sistema) de `rodar()` em média, pelos filhos já esperados (`RUSAGE_CHILDREN`)."""
        def filhos():
            uso = resource.getrusage(resource.RUSAGE_CHILDREN)
            return uso.ru_utime + uso.ru_stime
        antes = filhos()
        for _ in range(vezes):
            rodar()
        return (filhos() - antes) / vezes

    def git_falso(self, quando, segundos):
        """Um `git` que demora `segundos` quando a linha de comando contém `quando`; o resto vai ao git de verdade."""
        real = shutil.which("git", path=os.environ["PATH"])
        (self.bin / "git").write_text(
            f'#!/usr/bin/env bash\ncase "$*" in *"{quando}"*) sleep {segundos};; esac\nexec {real} "$@"\n', encoding="utf-8")
        (self.bin / "git").chmod(0o755)

    def test_git_lento_demais_diz_que_nao_conseguiu_checar_e_nao_afirma_falsidade(self):
        for quando, falso in (("--list", ("proteção", "não sabe seu")), ("for-each-ref", ("não existe",))):
            with self.subTest(quando=quando):
                self.git_falso(quando, 6)
                self.hook("SessionStart")
                texto = " ".join(self.cache()["problemas"])
                self.assertIn("Não consegui checar o git", texto)
                for frase in falso:
                    self.assertNotIn(frase, texto)

    def test_duas_sessoes_no_stop_avisam_uma_vez_so(self):
        self.estrago()
        self.hook("SessionStart")  # cache de hoje com problema ainda não avisado
        # `hoje` lento alarga a janela entre ler o cache e gravar "avisado": quem decide fora da trava avisa em dobro
        codigo = ("import sys, time; sys.path.insert(0, sys.argv[1]); import doutor; h = doutor.hoje; "
                  "doutor.hoje = lambda: (time.sleep(0.4), h())[1]; doutor.executar('doutor', doutor.principal)")
        entrada = json.dumps({"hook_event_name": "Stop", "session_id": "s", "cwd": str(self.proj)})
        procs = [subprocess.Popen([sys.executable, "-c", codigo, str(HOOK.parent)], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, env=self.env, cwd=self.proj) for _ in range(2)]
        for p in procs:  # as duas recebem a entrada antes de qualquer uma terminar
            p.stdin.write(entrada)
            p.stdin.close()
        saidas = [p.stdout.read() for p in procs]
        for p in procs:
            p.wait(timeout=30)
        self.assertEqual(len([o for o in saidas if o.strip()]), 1, saidas)

    def test_hooks_json_registra_o_doutor_so_em_sessionstart_e_stop(self):
        d = json.loads((RAIZ / "hooks/hooks.json").read_text(encoding="utf-8"))
        for evento in ("SessionStart", "Stop"):
            comandos = {h["args"][-1].rsplit("/", 1)[-1] for g in d["hooks"][evento] for h in g["hooks"]}
            self.assertIn("doutor.py", comandos, evento)
        no_prompt = [h["args"][-1].rsplit("/", 1)[-1] for g in d["hooks"].get("UserPromptSubmit", []) for h in g["hooks"]]
        self.assertEqual(no_prompt, ["ordens.py", "estado.py", "aviso_segredo.py"],
                         "o stdout dele viraria contexto: só o ordens e o estado (emendas \"ordens em vigor\" e \"estado na pergunta do dono\" da ADR 0003) e o aviso_segredo, só com systemMessage (BP10, item 21)")


class SempreAtualNoStop(Base):
    """v047 E6.6 (ADR 0017): no Stop, o doutor diz o aviso pendente e o adiamento repetido do estado do FORGE-SEMPRE-ATUAL, uma vez,
    sob a trava da ferramenta; o que não consegue ler fica para o próximo Stop e nunca come os outros avisos."""
    TEXTO = "A 0.47.2 falhou na checagem de início (hooks); o Forge voltou à 0.47.1 e fica nela até sair versão maior. Nada a fazer."

    def setUp(self):
        super().setUp()
        self.pasta = self.home / ".claude/plugins/data/forge-forge/forge/sempre-atual"

    hook, estrago = HookDoutor.hook, HookDoutor.estrago  # sem herdar: os testes do HookDoutor não rodam duas vezes

    def semear(self, estado):
        self.pasta.mkdir(parents=True, exist_ok=True, mode=0o700)
        (self.pasta / "estado.json").write_text(json.dumps(estado), encoding="utf-8")

    def estado(self):
        return json.loads((self.pasta / "estado.json").read_text(encoding="utf-8"))

    def mensagem(self, erro_interno=False):
        """A linha do Stop; sem `erro_interno`, o hook não pode ter caído (o `executar` engoliria a queda em silêncio)."""
        r = self.hook("Stop")
        self.assertEqual(r.returncode, 0, r.stderr)
        log = self.proj / ".forge/run/erros.log"
        self.assertEqual(log.exists(), erro_interno, log.read_text(encoding="utf-8") if log.exists() else "sem erros.log")
        return json.loads(r.stdout)["systemMessage"] if r.stdout.strip() else ""

    def test_aviso_sai_uma_vez_e_fica_marcado_no_estado(self):
        self.semear({"aviso": {"texto": self.TEXTO, "avisado": False}})
        self.assertIn("Forge: A 0.47.2 falhou", self.mensagem())
        self.assertIs(self.estado()["aviso"]["avisado"], True)
        self.assertEqual(self.mensagem(), "")

    def test_adiamento_unico_nao_avisa_e_o_repetido_avisa_uma_vez_por_contagem(self):
        self.semear({"adiamentos": {"user": {"n": 1, "desde": "2026-11-14"}}})
        self.assertEqual(self.mensagem(), "")
        self.semear({"adiamentos": {"user": {"n": 2, "desde": "2026-11-14"}}})
        self.assertIn("Forge adiado 2 vezes desde 2026-11-14 (trabalho em curso; escopo usuário)", self.mensagem())
        self.assertEqual(self.mensagem(), "", "a mesma contagem não repete")

    def test_sem_a_pasta_fica_em_silencio_e_nao_a_cria(self):
        self.assertEqual(self.mensagem(), "")
        self.assertFalse(self.pasta.parent.exists())

    def test_pasta_que_e_link_simbolico_nao_e_lida(self):
        alvo = self.tmp / "alvo"
        alvo.mkdir()
        (alvo / "estado.json").write_text(json.dumps({"aviso": {"texto": self.TEXTO, "avisado": False}}), encoding="utf-8")
        self.pasta.parent.mkdir(parents=True)
        self.pasta.symlink_to(alvo)
        self.assertEqual(self.mensagem(), "")
        self.assertIs(json.loads((alvo / "estado.json").read_text(encoding="utf-8"))["aviso"]["avisado"], False)

    def test_com_a_ferramenta_rodando_fica_para_o_proximo_stop(self):
        import fcntl
        self.semear({"aviso": {"texto": self.TEXTO, "avisado": False}})
        with open(self.pasta / ".trava", "a") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            self.assertEqual(self.mensagem(), "")
        self.assertIs(self.estado()["aviso"]["avisado"], False)
        self.assertIn("voltou à 0.47.1", self.mensagem())

    def test_estado_sem_json_valido_ou_fora_de_forma_fica_em_silencio(self):
        for conteudo in ("{quebrado", json.dumps([{"aviso": {"texto": self.TEXTO}}]), json.dumps({"aviso": "texto solto"})):
            with self.subTest(conteudo=conteudo[:20]):
                self.pasta.mkdir(parents=True, exist_ok=True)
                (self.pasta / "estado.json").write_text(conteudo, encoding="utf-8")
                self.assertEqual(self.mensagem(), "")

    def test_adiamentos_fora_de_forma_nao_comem_o_aviso(self):
        self.semear({"adiamentos": [["user", {"n": 5}]], "aviso": {"texto": self.TEXTO, "avisado": False}})
        self.assertIn("voltou à 0.47.1", self.mensagem())

    def test_contagem_que_nao_e_inteiro_nao_avisa(self):
        self.semear({"adiamentos": {"user": {"n": True}, "project": {"n": "9"}, "local": "x"}})
        self.assertEqual(self.mensagem(), "")

    def test_falha_ao_ler_o_estado_nao_come_o_aviso_do_doutor(self):
        self.estrago()
        self.semear({"aviso": {"texto": self.TEXTO, "avisado": False}})
        (self.pasta / ".trava").mkdir()  # abrir a trava falha (OSError) mesmo como root
        mensagem = self.mensagem(erro_interno=True)
        self.assertTrue(mensagem.startswith("Forge doutor: "), mensagem)
        self.assertNotIn("voltou à", mensagem)


class CaminhosNaSessao(Base):
    """E18.1 (0.45.7): no SessionStart o doutor põe as pastas de `caminhos_extra` no fim do PATH da sessão (`CLAUDE_ENV_FILE`)."""

    def setUp(self):
        super().setUp()
        self.arquivo_env = self.tmp / "sessao.env"
        self.pasta = self.tmp / "fer ra'mentas"  # espaço e aspa: a linha precisa sair citada
        self.pasta.mkdir()
        self.pasta.chmod(0o755)
        self.cache = self.proj / ".forge" / "run" / "doutor"

    def config(self, *pastas):
        self.escrever(".forge/config.json", json.dumps({"caminhos_extra": [str(p) for p in pastas]}))

    def abrir(self, com_arquivo=True):
        env = dict(self.env, **({"CLAUDE_ENV_FILE": str(self.arquivo_env)} if com_arquivo else {}))
        entrada = {"hook_event_name": "SessionStart", "session_id": "s1", "cwd": str(self.proj), "source": "startup"}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(entrada), env=env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def erros(self):
        log = self.proj / ".forge" / "run" / "erros.log"
        return log.read_text(encoding="utf-8") if log.exists() else ""

    def path_da_sessao(self):
        r = subprocess.run(["bash", "--noprofile", "--norc", "-c", '. "$1"; printf %s "$PATH"', "_", str(self.arquivo_env)],
                           env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True, timeout=10)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_pasta_boa_vai_ao_fim_do_path(self):
        self.config(self.pasta)
        self.abrir()
        self.assertEqual(self.path_da_sessao(), f"/usr/bin:/bin:{self.pasta}")
        self.assertTrue(self.cache.exists(), "o diagnóstico segue depois")

    def test_pasta_que_nao_passa_fica_de_fora_com_aviso_e_nada_se_grava(self):
        aberta = self.tmp / "aberta"
        aberta.mkdir()
        aberta.chmod(0o777)
        self.config(aberta, "relativa")
        self.abrir()
        self.assertFalse(self.arquivo_env.exists(), "sem pasta boa, o arquivo de ambiente não muda")
        self.assertIn("ignorada (precisa ser do usuário", self.erros())
        self.assertIn("ignorada (precisa ser caminho absoluto", self.erros())

    def test_sem_arquivo_de_ambiente_nada_muda_e_o_diagnostico_segue(self):
        self.config(self.pasta)
        self.abrir(com_arquivo=False)
        self.assertEqual(self.erros(), "")
        self.assertTrue(self.cache.exists())

    def test_resume_e_compact_nao_repetem_a_linha(self):
        self.config(self.pasta)
        for _ in range(3):
            self.abrir()
        self.assertEqual(len(self.arquivo_env.read_text(encoding="utf-8").splitlines()), 1)

    def test_arquivo_sem_quebra_no_fim_ganha_linha_propria(self):
        self.arquivo_env.write_text("export A=1", encoding="utf-8")
        self.config(self.pasta)
        self.abrir()
        linhas = self.arquivo_env.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[0], "export A=1")
        self.assertEqual(self.path_da_sessao(), f"/usr/bin:/bin:{self.pasta}")


class Frequencia(Base):
    """Antes de abrir o Jarvis, antes de atualizar o projeto e antes de abrir PR."""

    def test_atalho_jarvis_roda_o_doutor_antes_do_claude(self):
        # o doutor vem da pasta do script (o trampolim leva ao installPath ativo): raiz falsa com o doutor de mentira
        raiz = self.tmp / "raiz-do-plugin"
        (raiz / "bin").mkdir(parents=True)
        (raiz / "scripts").mkdir()
        shutil.copy(RAIZ / "scripts/jarvis", raiz / "scripts/jarvis")
        (raiz / "bin/forge-doutor").write_text(f'#!/usr/bin/env bash\necho doutor >> {self.tmp}/ordem\n', encoding="utf-8")
        (raiz / "bin/forge-doutor").chmod(0o755)
        (self.bin / "claude").write_text(f'#!/usr/bin/env bash\n[ "$1" = plugin ] || echo claude >> {self.tmp}/ordem\n', encoding="utf-8")
        (self.bin / "claude").chmod(0o755)
        r = subprocess.run(["bash", str(raiz / "scripts/jarvis"), "--sem-tmux"], env=self.env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.tmp / "ordem").read_text(encoding="utf-8").split(), ["doutor", "claude"])

    def test_atalho_sem_o_plugin_instalado_abre_o_jarvis_do_mesmo_jeito(self):
        (self.bin / "claude").write_text(f'#!/usr/bin/env bash\n[ "$1" = plugin ] || echo claude >> {self.tmp}/ordem\n', encoding="utf-8")
        (self.bin / "claude").chmod(0o755)
        r = subprocess.run(["bash", str(RAIZ / "scripts/jarvis"), "--sem-tmux"], env=self.env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.tmp / "ordem").read_text(encoding="utf-8").split(), ["claude"])

    def test_forge_upgrade_chama_o_doutor_antes_de_atualizar(self):
        texto = (RAIZ / "bin/forge-upgrade").read_text(encoding="utf-8")
        self.assertIn("forge-doutor", texto)

    def test_doutor_e_subcomando_do_forge(self):
        r = subprocess.run(["bash", str(RAIZ / "bin/forge"), "doutor", "--rapido"], env=self.env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertIn("doutor", subprocess.run(["bash", str(RAIZ / "bin/forge")], env=self.env, capture_output=True,
                                               text=True).stdout)

    def test_o_tech_lead_roda_o_doutor_antes_de_abrir_pr(self):
        texto = (RAIZ / "agents/tech-lead.md").read_text(encoding="utf-8")
        self.assertIn("forge doutor --rapido", texto)


class CacheDoPlugin(unittest.TestCase):
    """M11: só saem do cache as versões antigas do Forge fora de todo installPath, nunca as duas maiores nem atalho."""
    def setUp(self):
        sys.path.insert(0, str(RAIZ / "bin"))
        import forge_versoes
        self.fv = forge_versoes
        self.casa = Path(tempfile.mkdtemp(prefix="cache-"))
        self.addCleanup(shutil.rmtree, self.casa, ignore_errors=True)
        self.forge = self.casa / ".claude" / "plugins" / "cache" / "mkt" / "forge"
        for v in ("0.40.0", "0.41.0", "0.42.0", "0.43.0"):
            self.versao(v)
        self.instalados(["0.41.0"])

    def versao(self, v, nome="forge"):
        pasta = self.forge / v / ".claude-plugin"
        pasta.mkdir(parents=True)
        (pasta / "plugin.json").write_text(json.dumps({"name": nome, "version": v}), encoding="utf-8")

    def instalados(self, versoes):
        dados = {"version": 2, "plugins": {"forge@mkt": [{"installPath": str(self.forge / v)} for v in versoes]}}
        (self.casa / ".claude" / "plugins" / "installed_plugins.json").write_text(json.dumps(dados), encoding="utf-8")

    def sem_erro(self, funcao, *args):
        """Na dúvida, nada sai: o cache fora da forma nunca derruba o doutor (a exceção vira falha do teste, não erro)."""
        try:
            return funcao(*args)
        except Exception as erro:  # noqa: BLE001
            self.fail(f"{funcao.__name__} levantou {type(erro).__name__}: {erro}")

    def antigas(self):
        return sorted(p.name for p in self.sem_erro(self.fv.versoes_antigas_do_cache, self.casa)[0])

    def test_fica_a_em_uso_e_as_duas_maiores(self):
        self.assertEqual(self.antigas(), ["0.40.0"])

    def test_sem_conferir_o_em_uso_nada_sai(self):
        (self.casa / ".claude" / "plugins" / "installed_plugins.json").write_text("{", encoding="utf-8")
        self.assertEqual(self.antigas(), [])
        self.instalados(["9.9.9"])  # installPath que não resolve
        self.assertEqual(self.antigas(), [])

    def test_pasta_fora_da_forma_ou_atalho_nao_sai(self):
        self.versao("0.39.0", nome="outro")
        (self.forge / "0.38.0").symlink_to(self.forge / "0.40.0")
        (self.forge / "lixo").mkdir()
        self.assertEqual(self.antigas(), ["0.40.0"])

    def test_remover_apaga_registra_e_pula_a_que_passou_a_ser_usada(self):
        self.versao("0.39.0")
        lista = self.sem_erro(self.fv.versoes_antigas_do_cache, self.casa)[0]
        self.instalados(["0.41.0", "0.39.0"])
        estado = self.casa / "estado"
        with unittest.mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(estado)}):
            apagadas, puladas = self.sem_erro(self.fv.remover_do_cache, lista, self.casa)
        self.assertEqual(([p.name for p in apagadas], [p.name for p in puladas]), (["0.40.0"], ["0.39.0"]))
        self.assertFalse((self.forge / "0.40.0").exists())
        self.assertTrue((self.forge / "0.39.0").exists())
        self.assertIn("0.40.0", (estado / "forge" / "cache-removido.log").read_text(encoding="utf-8"))


    def test_sem_casa_vale_a_do_usuario(self):  # Q55: o padrão de `casa_` é a casa do usuário
        with unittest.mock.patch.object(self.fv, "casa", return_value=self.casa):
            self.assertEqual(sorted(p.name for p in self.sem_erro(self.fv.versoes_antigas_do_cache)[0]), ["0.40.0"])

    def test_cache_ausente_ou_installed_ilegivel_nada_sai(self):  # Q44 e Q53, sem erro
        self.assertEqual(self.sem_erro(self.fv.fora_de_uso, [self.forge / "0.40.0"], None, []), [])
        shutil.rmtree(self.casa / ".claude" / "plugins" / "cache")
        self.assertEqual(self.sem_erro(self.fv.candidatas_do_cache, self.casa), [])

    def test_installpath_fora_da_forma_nada_sai(self):  # Q50
        dados = {"version": 2, "plugins": {"forge@mkt": [{"installPath": 3}]}}
        (self.casa / ".claude" / "plugins" / "installed_plugins.json").write_text(json.dumps(dados), encoding="utf-8")
        self.assertIsNone(self.sem_erro(self.fv.caminhos_em_uso, self.casa))
        self.assertEqual(self.antigas(), [])

    def test_protege_a_copia_do_claude_plugin_root(self):  # Q52
        with unittest.mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_ROOT": str(self.forge / "0.40.0")}):
            self.assertEqual(self.antigas(), [])
        with unittest.mock.patch.dict(os.environ):
            os.environ.pop("CLAUDE_PLUGIN_ROOT", None)
            self.assertNotIn(self.forge / "0.40.0", self.sem_erro(self.fv.protegidas_da_sessao))

    def test_tamanho_soma_os_bytes_e_respeita_o_teto(self):  # Q56 (CM-11)
        (self.forge / "0.40.0" / "dados.bin").write_bytes(b"x" * 1000)
        total = self.sem_erro(self.fv.tamanho, self.forge / "0.40.0")
        self.assertIsInstance(total, int)
        self.assertGreaterEqual(total, 1000)
        with unittest.mock.patch.object(self.fv.time, "monotonic", side_effect=[0.0, 10.0, 10.0]):
            self.assertIsNone(self.sem_erro(self.fv.tamanho, self.forge / "0.40.0", 5.0))


class DoutorVersao(ap.Base):
    """VD-2 reduzida: consulta com falha não marca o dia; o cache diz `defasado`; o texto certo por superfície."""

    def setUp(self):
        super().setUp()
        self.publicado = self.tmp / "publicado.git"
        self.g("init", "-q", "--bare", "-b", "main", str(self.publicado), cwd=self.tmp)
        remoto_sem_manutencao(self.publicado)
        semente = self.tmp / "semente"
        self.g("clone", "-q", str(self.publicado), str(semente), cwd=self.tmp)
        (semente / "a").write_text("1\n", encoding="utf-8")
        self.g("add", "-A", cwd=semente)
        self.g("commit", "-q", "-m", "a", cwd=semente)
        self.g("push", "-q", "origin", "main", cwd=semente)
        self.semente = semente
        self.proj = self.tmp / "proj"
        self.g("init", "-q", "-b", "main", str(self.proj), cwd=self.tmp)
        (self.proj / ".forge").mkdir()
        (self.proj / ".forge/versao").write_text("0.1.0\n", encoding="utf-8")
        self.env.update(FORGE_HOJE=HOJE, FORGE_PERMITE_LOCAL="1", FORGE_REPO_URL=str(self.publicado))
        self.versao = json.loads((RAIZ / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]

    def tag(self, nome):
        self.g("tag", nome, cwd=self.semente)
        self.g("push", "-q", "origin", f"refs/tags/{nome}", cwd=self.semente)

    def stop(self):
        entrada = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(self.proj)}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(entrada), env=self.env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def cache(self):
        arq = self.proj / ".forge/run/versao-nova"
        return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None

    def mais_nova(self):
        a, b, c = (int(n) for n in self.versao.split("."))
        return f"{a}.{b}.{c + 1}"

    def test_versao_nova_avisa_que_entra_sozinha_e_grava_o_cache(self):  # v047 E6.6 (ADR 0017, RD10): sem comando ao dono
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        r = self.stop()
        self.assertIn(f"Saiu a versão {nova}", r.stdout)
        self.assertIn("próxima abertura do Jarvis", r.stdout)
        self.assertNotIn("forge atualizar", r.stdout)
        self.assertNotIn("jarvis-forge", r.stdout)
        cache = self.cache()
        self.assertEqual((cache["data"], cache["defasado"], cache["atual"], cache["ultima"]), (HOJE, True, self.versao, nova))

    def _virar_o_dia(self):
        antigo = self.cache()
        antigo["data"] = "2026-10-19"
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(antigo), encoding="utf-8")

    def test_a_mesma_versao_nova_nao_avisa_de_novo_no_dia_seguinte(self):
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        self.assertIn(f"Saiu a versão {nova}", self.stop().stdout)
        self._virar_o_dia()
        self.assertNotIn("Saiu a versão", self.stop().stdout)
        cache = self.cache()
        self.assertEqual((cache["data"], cache["defasado"], cache["avisado"]), (HOJE, True, True))  # o atraso segue provado

    def test_versao_ainda_mais_nova_avisa_no_dia_seguinte(self):
        self.tag(f"v{self.mais_nova()}")
        self.stop()
        a, b, c = (int(n) for n in self.versao.split("."))
        outra = f"{a}.{b}.{c + 2}"
        self.tag(f"v{outra}")
        self._virar_o_dia()
        self.assertIn(f"Saiu a versão {outra}", self.stop().stdout)

    def test_versao_em_uso_diferente_com_a_mesma_ultima_avisa_no_dia_seguinte(self):
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        self.stop()
        antigo = self.cache()
        antigo.update(data="2026-10-19", atual="0.0.1")  # o plugin em uso era outro quando se avisou
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(antigo), encoding="utf-8")
        self.assertIn(f"Saiu a versão {nova}", self.stop().stdout)

    def test_versao_nova_ainda_nao_avisada_de_dia_anterior_avisa_no_dia_seguinte(self):
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        self.stop()
        antigo = self.cache()
        antigo.update(data="2026-10-19", avisado=False)  # o aviso daquele dia nunca saiu
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(antigo), encoding="utf-8")
        self.assertIn(f"Saiu a versão {nova}", self.stop().stdout)

    def test_falha_do_relogio_no_stop_nao_come_o_aviso_de_versao(self):
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import doutor\n"
                  "def quebra(hook): raise OSError('disco cheio')\n"
                  "doutor.aviso_de_relogio = quebra; doutor.executar('doutor', doutor.principal)")
        entrada = json.dumps({"hook_event_name": "Stop", "session_id": "s", "cwd": str(self.proj)})
        r = subprocess.run([sys.executable, "-c", codigo, str(HOOK.parent)], input=entrada, capture_output=True, text=True,
                           env=self.env, cwd=self.proj, timeout=30)
        self.assertIn(f"Saiu a versão {nova}", r.stdout)

    def test_em_dia_grava_o_cache_sem_defasado_e_marca_o_dia(self):
        self.tag(f"v{self.versao}")
        self.assertNotIn("Saiu a versão", self.stop().stdout)
        cache = self.cache()
        self.assertEqual((cache["data"], cache["defasado"]), (HOJE, False))

    def test_consulta_com_falha_nao_marca_o_dia_e_tenta_de_novo(self):
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        self.assertNotIn("Saiu a versão", self.stop().stdout)
        cache = self.cache()
        self.assertNotEqual(cache.get("data"), HOJE)
        self.assertIn("falhou_em", cache)
        # o endereço volta e a espera da falha passou: a próxima consulta avisa (o dia não tinha sido marcado)
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        self.env["FORGE_REPO_URL"] = str(self.publicado)
        cache["falhou_em"] = time.time() - 3600
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(cache), encoding="utf-8")
        self.assertIn(f"Saiu a versão {nova}", self.stop().stdout)
        self.assertEqual(self.cache()["data"], HOJE)

    def test_depois_de_uma_falha_espera_antes_de_consultar_de_novo(self):
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        self.stop()
        primeira = self.cache()["falhou_em"]
        self.stop()  # dentro da espera: não consulta, não regrava
        self.assertEqual(self.cache()["falhou_em"], primeira)

    def test_falha_nao_apaga_a_prova_de_atraso_ja_gravada(self):
        nova = self.mais_nova()
        self.tag(f"v{nova}")
        self.stop()
        antigo = self.cache()
        antigo["data"] = "2026-10-19"  # outro dia, e agora a consulta falha
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(antigo), encoding="utf-8")
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        self.stop()
        cache = self.cache()
        self.assertEqual((cache["defasado"], cache["ultima"], cache["data"]), (True, nova, "2026-10-19"))

    def test_consulta_desligada_fica_no_cache_e_nao_apaga_a_prova_de_atraso(self):
        self.env["FORGE_VERIFICAR_VERSAO"] = "0"
        self.stop()
        self.assertEqual(self.cache()["consulta"], "desligada")  # o forge-check diz `versão não conferida`, não fica mudo
        antigo = {"data": "2026-10-19", "defasado": True, "atual": self.versao, "ultima": self.mais_nova(), "texto": "x"}
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(antigo), encoding="utf-8")
        self.stop()
        cache = self.cache()
        self.assertEqual((cache["defasado"], cache["ultima"], cache["consulta"]), (True, antigo["ultima"], "desligada"))

    def test_o_aviso_do_hook_nunca_entra_no_contexto_do_modelo(self):
        self.tag(f"v{self.mais_nova()}")
        saida = json.loads(self.stop().stdout)
        self.assertEqual(list(saida), ["systemMessage"])  # ADR 0003: só ao usuário

    def test_o_texto_da_sessao_do_forge_diz_que_a_copia_vigente_avanca_sozinha(self):  # v047 E6.6 (ADR 0017)
        sys.path.insert(0, str(RAIZ / "bin"))
        import forge_versoes
        texto = forge_versoes.texto_de_versao_nova("0.20.0", "0.22.0", "forge")
        self.assertIn("cópia vigente avança sozinha na próxima abertura da sessão do Forge", texto)
        self.assertIn("próxima abertura do Jarvis", forge_versoes.texto_de_versao_nova("0.20.0", "0.22.0", "projeto"))


class JarvisForgeDefasagem(ap.Base):
    """VD-1: o `jarvis-forge` avisa em toda abertura e reanexação quando a cópia vigente está atrás da origin/develop."""

    def setUp(self):
        super().setUp()
        self.origem = self.tmp / "origem.git"
        self.g("init", "-q", "--bare", "-b", "develop", str(self.origem), cwd=self.tmp)
        remoto_sem_manutencao(self.origem)
        self.semente = self.tmp / "semente"
        self.g("clone", "-q", str(self.origem), str(self.semente), cwd=self.tmp)
        (self.semente / "bin").mkdir()
        fc = self.semente / "bin/forge-check"
        fc.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        fc.chmod(0o755)
        self.publicar("inicial")
        self.g("clone", "-q", str(self.origem), str(self.home / "Forge"), cwd=self.tmp)
        self.vigente = self.home / ".local/share/forge/vigente"
        self.log = self.tmp / "chamadas"
        falsos = self.tmp / "bin"
        falsos.mkdir()
        for nome in ("claude", "tmux"):
            falso = falsos / nome
            falso.write_text(f'#!/usr/bin/env bash\necho "{nome} $*" >> "{self.log}"\n', encoding="utf-8")
            falso.chmod(0o755)
        self.env.update(PATH=f"{falsos}:{self.env['PATH']}", XDG_STATE_HOME=str(self.tmp / "estado"))
        self.assertEqual(self.rodar().returncode, 0)  # cria a cópia vigente
        self.head_inicial = self.head()

    def publicar(self, msg):
        (self.semente / "a.txt").write_text(msg + "\n", encoding="utf-8")
        self.g("add", "-A", cwd=self.semente)
        self.g("commit", "-q", "-m", msg, cwd=self.semente)
        self.g("push", "-q", "origin", "develop", cwd=self.semente)

    def head(self):
        return self.g("rev-parse", "HEAD", cwd=self.vigente)

    def data_da_copia(self):
        return self.g("log", "-1", "--format=%cs", "HEAD", cwd=self.vigente)

    def rodar(self, *args, sem_tmux=True):
        return subprocess.run(["bash", str(RAIZ / "scripts/jarvis-forge"), *args, *(["--sem-tmux"] if sem_tmux else [])],
                              env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90, cwd=self.tmp)

    def test_com_a_sessao_aberta_atras_avisa_a_data_e_o_comando_sem_trocar_o_plugin(self):
        self.publicar("novo")
        r = self.rodar(sem_tmux=False)  # o tmux falso diz que a sessão já existe
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"a sessão aberta usa a cópia de {self.data_da_copia()}", r.stderr)
        self.assertIn("jarvis-forge --atualizar-vigente", r.stderr)
        self.assertEqual(self.head(), self.head_inicial, "o plugin foi trocado sob a sessão aberta")

    def test_o_aviso_se_repete_em_toda_reanexacao(self):
        self.publicar("novo")
        for _ in range(2):
            self.assertIn("a sessão aberta usa a cópia de", self.rodar(sem_tmux=False).stderr)

    def test_com_a_sessao_aberta_em_dia_fica_em_silencio(self):
        r = self.rodar(sem_tmux=False)
        self.assertNotIn("ATRASADO", r.stderr)
        self.assertNotIn("a sessão aberta usa", r.stderr)

    def test_com_a_sessao_aberta_e_sem_rede_diz_atrasado_desde_a_data(self):
        self.origem.rename(self.tmp / "sumiu.git")
        r = self.rodar(sem_tmux=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"ATRASADO desde {self.data_da_copia()}", r.stderr)
        self.assertIn("jarvis-forge --atualizar-vigente", r.stderr)

    def test_rev_list_com_falha_depois_do_fetch_diz_atrasado_desde_a_data(self):
        git_real = shutil.which("git", path=self.env["PATH"])
        falso = self.tmp / "bin" / "git"
        falso.write_text(f'#!/usr/bin/env bash\n[[ " $* " == *" rev-list "* ]] && exit 128\nexec "{git_real}" "$@"\n', encoding="utf-8")
        falso.chmod(0o755)
        r = self.rodar(sem_tmux=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"ATRASADO desde {self.data_da_copia()}", r.stderr)

    def test_abertura_sem_rede_diz_atrasado_desde_a_data(self):
        self.origem.rename(self.tmp / "sumiu.git")
        r = self.rodar()
        self.assertIn(f"ATRASADO desde {self.data_da_copia()}", r.stderr)
        self.assertEqual(len([l for l in r.stderr.splitlines() if "sem rede" in l]), 1)

    def test_abertura_com_recusa_diz_atrasado_desde_a_data(self):
        (self.vigente / "a.txt").write_text("sujo\n", encoding="utf-8")
        self.publicar("novo")
        r = self.rodar()
        self.assertIn("mudanças locais", r.stderr)
        self.assertIn(f"ATRASADO desde {self.data_da_copia()}", r.stderr)

    def test_abertura_que_atualiza_nao_avisa_atraso(self):
        self.publicar("novo")
        r = self.rodar()
        self.assertIn("atualizada", r.stderr)
        self.assertNotIn("ATRASADO", r.stderr)

    def test_dev_nao_avisa(self):
        self.publicar("novo")
        self.assertNotIn("ATRASADO", self.rodar("--dev").stderr)



# Aviso de versão parada (v0478 E69.3, opção A do desenho aviso-versao-parada): o doutor, no Stop, diz a causa e o
# comando exato a partir de 2 dias de atraso, um por dia; sem rede usa a última versão guardada com a data; mede em
# `.forge/run/versao-parada.log`. T1 do desenho: `test_p1_*` e `test_p2_*` reproduzem os dois casos principais e ficam
# vermelhos na base (bead3e53), que só avisava uma vez por versão, com "Nada a fazer".
_a, _b, _c = (int(n) for n in VERSAO.split("."))
NOVA = f"{_a}.{_b}.{_c + 1}"
D0, D1, D2, D3 = "2026-11-01", "2026-11-02", "2026-11-03", "2026-11-04"


class VersaoParada(ap.Base):
    def setUp(self):
        super().setUp()
        self.publicado = self.tmp / "publicado.git"
        self.g("init", "-q", "--bare", "-b", "main", str(self.publicado), cwd=self.tmp)
        remoto_sem_manutencao(self.publicado)
        semente = self.tmp / "semente"
        self.g("clone", "-q", str(self.publicado), str(semente), cwd=self.tmp)
        (semente / "a").write_text("1\n", encoding="utf-8")
        self.g("add", "-A", cwd=semente)
        self.g("commit", "-q", "-m", "a", cwd=semente)
        self.g("tag", f"v{NOVA}", cwd=semente)
        self.g("push", "-q", "origin", "main", f"refs/tags/v{NOVA}", cwd=semente)
        self.proj = self.tmp / "proj"
        self.g("init", "-q", "-b", "main", str(self.proj), cwd=self.tmp)
        (self.proj / ".forge").mkdir()
        (self.proj / ".forge/versao").write_text(VERSAO + "\n", encoding="utf-8")
        self.env.update(FORGE_PERMITE_LOCAL="1", FORGE_REPO_URL=str(self.publicado))
        self.instalada([{"scope": "user", "version": VERSAO}])
        self.sempre = self.home / ".claude/plugins/data/forge-forge/forge/sempre-atual"

    def instalada(self, entradas, texto=None):
        arq = self.home / ".claude/plugins/installed_plugins.json"
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto if texto is not None else json.dumps({"version": 2, "plugins": {"forge@forge": entradas}}),
                       encoding="utf-8")

    def estado(self, estado=None, registro=None):
        self.sempre.mkdir(parents=True, exist_ok=True)
        self.sempre.chmod(0o700)
        if estado is not None:
            (self.sempre / "estado.json").write_text(json.dumps(estado), encoding="utf-8")
        if registro is not None:
            (self.sempre / "registro.log").write_text(registro, encoding="utf-8")

    def stop(self, dia):
        self.env["FORGE_HOJE"] = dia
        entrada = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(self.proj)}
        r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(entrada), env=self.env, cwd=self.proj,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        erros = self.proj / ".forge/run/erros.log"
        self.assertFalse(erros.exists() and erros.read_text(encoding="utf-8").strip(), "erro interno no hook")
        return json.loads(r.stdout)["systemMessage"] if r.stdout.strip() else ""

    def parado_em(self, dia):
        self.assertIn(f"Saiu a versão {NOVA}", self.stop(D0))
        return self.stop(dia)

    def medida(self):
        arq = self.proj / ".forge/run/versao-parada.log"
        return arq.read_text(encoding="utf-8").splitlines() if arq.exists() else []

    # T1: os dois casos principais ------------------------------------------------------------------
    def test_p1_sessao_antiga_diz_que_a_instalada_ja_subiu_e_manda_sair(self):
        self.instalada([{"scope": "user", "version": NOVA}])
        msg = self.parado_em(D2)
        self.assertIn(f"Forge parado há 2 dias: esta sessão usa a {VERSAO} e a instalada já é a {NOVA}", msg)
        self.assertIn("digite /exit e rode jarvis no terminal", msg)
        self.assertNotIn("Nada a fazer", msg)

    def test_p2_sem_o_atalho_manda_abrir_pelo_jarvis_ou_forge_atualizar(self):
        msg = self.parado_em(D2)
        self.assertIn(f"Forge parado há 2 dias: você usa a {VERSAO} e a main está na {NOVA}", msg)
        self.assertIn("abra pelo jarvis; ou, num terminal fora do Claude: forge atualizar", msg)
        self.assertNotIn("Nada a fazer", msg)

    # Quando e quantas vezes ---------------------------------------------------------------------------
    def test_antes_de_2_dias_fica_em_silencio(self):
        self.assertNotIn("parado", self.parado_em(D1))

    def test_um_por_dia_e_volta_no_dia_seguinte_com_a_contagem(self):
        self.assertIn("parado há 2 dias", self.parado_em(D2))
        self.assertNotIn("parado", self.stop(D2))
        self.assertIn("parado há 3 dias", self.stop(D3))

    def test_causa_que_muda_no_mesmo_dia_avisa_de_novo(self):
        self.assertIn("você usa a", self.parado_em(D2))
        self.estado(registro=f"2026-11-03T00:00:00Z\tabertura\t-\t-\t-\t-\tfalhou:origem-da-tag\n")
        self.assertIn("a atualização automática falhou (origem-da-tag)", self.stop(D2))

    # Causas pelo estado da forge-sempre-atual -------------------------------------------------------
    def test_p3_adiamento_repetido_diz_quantas_vezes(self):
        self.estado({"adiamentos": {"user": {"n": 3, "desde": D0}, "project": {"n": 1, "desde": D1}}})
        msg = self.parado_em(D2)
        self.assertIn(f"Forge parado há 2 dias na {VERSAO} (main na {NOVA}): a atualização foi adiada 3 vezes", msg)
        self.assertIn("quando o trabalho parar, digite /exit e rode jarvis", msg)

    def test_p4_falha_da_ferramenta_diz_a_etapa_e_o_comando(self):
        self.estado({}, "x\tabertura\t-\t-\t-\t-\tfalhou:lista:sem resposta\n")
        msg = self.parado_em(D2)
        self.assertIn("a atualização automática falhou (lista). Para atualizar, num terminal fora do Claude: forge atualizar", msg)

    def test_registro_que_terminou_bem_nao_e_falha(self):  # e sem estado.json: nada a ler, sem erro
        self.estado(registro="x\tabertura\t-\t-\t-\t-\tfalhou:lista\nx\tabertura\tuser\t-\t1\t2\tatualizado\n")
        self.assertIn("você usa a", self.parado_em(D2))

    def test_branch_do_modelo_que_nao_nasceu_nao_e_a_causa(self):
        """v049 E1.4031 · a linha do modelo é da branch automática: a causa vem da linha anterior a ela"""
        modelo = "x\tatalho\tmodelo\t/p\t-\t-\tfalhou:modelo:a config do projeto define filtro\n"
        self.estado(registro="x\tatalho\tuser\t-\t1\t1\tem_dia\n" + modelo)
        self.assertIn("você usa a", self.parado_em(D2))
        self.estado(registro="x\tabertura\t-\t-\t-\t-\tfalhou:lista\n" + modelo)
        self.assertIn("a atualização automática falhou (lista)", self.stop(D3))

    def test_falha_sem_etapa_ou_com_etapa_estranha_nao_vai_ao_texto(self):
        self.estado(registro="x\tabertura\t-\t-\t-\t-\tfalhou\n")
        self.assertIn("a atualização automática falhou (?)", self.parado_em(D2))
        self.estado(registro="x\tabertura\t-\t-\t-\t-\tfalhou:<Etapa Com Espaço>\n")
        self.assertIn("a atualização automática falhou (?)", self.stop(D3))

    def test_estado_da_ferramenta_fora_da_forma_cai_no_texto_sem_o_atalho(self):
        for i, estado in enumerate(([], {"adiamentos": []}, {"adiamentos": {"user": {"n": "3"}}}, {"adiamentos": {"user": {"n": 0}}})):
            with self.subTest(estado=estado):
                self.estado(estado)
                (self.proj / ".forge/run/versao-parada").unlink(missing_ok=True)
                self.stop(D0)
                self.assertIn("você usa a", self.stop(f"2026-11-{3 + 2 * i:02d}"))

    def test_pasta_da_ferramenta_que_e_link_nao_e_lida(self):
        real = self.tmp / "outra"
        real.mkdir()
        (real / "registro.log").write_text("x\tabertura\t-\t-\t-\t-\tfalhou:lista\n", encoding="utf-8")
        self.sempre.parent.mkdir(parents=True, exist_ok=True)
        self.sempre.symlink_to(real)
        self.assertIn("você usa a", self.parado_em(D2))

    # A versão instalada (R2: leitura em falha cai no texto P2) --------------------------------------
    def test_instalada_ilegivel_cai_no_texto_sem_o_atalho(self):
        self.instalada(None, texto="{quebrado")
        self.assertIn("você usa a", self.parado_em(D2))

    def test_instalada_fora_da_forma_nao_quebra(self):
        for i, entradas in enumerate((5, [{"scope": "user", "version": "x"}, {"scope": "user", "version": NOVA}])):
            with self.subTest(entradas=entradas):
                self.instalada(entradas)
                (self.proj / ".forge/run/versao-parada").unlink(missing_ok=True)
                self.stop(D0)
                self.assertIn("você usa a" if i == 0 else "a instalada já é a", self.stop(f"2026-11-{3 + 2 * i:02d}"))

    def test_instalada_de_outro_projeto_nao_conta(self):
        self.instalada([{"scope": "project", "projectPath": str(self.tmp / "outro"), "version": NOVA}])
        self.assertIn("você usa a", self.parado_em(D2))

    def test_instalada_do_proprio_projeto_conta(self):
        self.instalada([{"scope": "project", "projectPath": str(self.proj), "version": NOVA}])
        self.assertIn("a instalada já é a", self.parado_em(D2))

    # Sem rede, superfície e medida ----------------------------------------------------------------------
    def test_sem_rede_usa_a_ultima_guardada_com_a_data(self):
        self.assertIn("Saiu a versão", self.stop(D0))
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        msg = self.stop(D2)
        self.assertIn("Forge parado há 2 dias", msg)
        self.assertIn(f"(main vista em {D0}, sem conferir hoje)", msg)

    def test_data_guardada_fora_da_forma_nao_vai_ao_texto(self):
        self.stop(D0)
        cache = self.proj / ".forge/run/versao-nova"
        cache.write_text(json.dumps({**json.loads(cache.read_text(encoding="utf-8")), "data": "<lixo>"}), encoding="utf-8")
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        msg = self.stop(D2)
        self.assertIn("Forge parado há 2 dias", msg)
        self.assertNotIn("main vista em", msg)

    def test_estado_proprio_fora_da_forma_recomeca_a_contagem(self):
        run = self.proj / ".forge/run"
        run.mkdir(parents=True)
        (run / "versao-parada").write_text("[]", encoding="utf-8")
        self.stop(D0)
        self.assertEqual(json.loads((run / "versao-parada").read_text(encoding="utf-8")), {"versao": NOVA, "vista_em": D0})

    def test_na_sessao_do_forge_o_comando_e_o_jarvis_forge(self):
        (self.proj / ".claude-plugin").mkdir()
        (self.proj / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "forge"}), encoding="utf-8")
        self.instalada([{"scope": "user", "version": NOVA}])
        self.assertIn("digite /exit e rode jarvis-forge no terminal", self.parado_em(D2))

    def test_em_dia_nao_avisa_nem_mede(self):
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        self.stop(D0)
        self.assertNotIn("parado", self.stop(D3))
        self.assertEqual(self.medida(), [])

    def test_em_dia_com_a_ultima_igual_nao_guarda_versao_vista(self):
        run = self.proj / ".forge/run"
        run.mkdir(parents=True)
        (run / "versao-nova").write_text(json.dumps({"data": D3, "defasado": False, "atual": VERSAO, "ultima": VERSAO}),
                                         encoding="utf-8")
        self.assertNotIn("parado", self.stop(D3))
        self.assertFalse((run / "versao-parada").exists())

    def test_alcance_sem_aviso_nao_mede(self):
        run = self.proj / ".forge/run"
        run.mkdir(parents=True)
        (run / "versao-parada").write_text(json.dumps({"versao": VERSAO, "vista_em": D0}), encoding="utf-8")
        self.env["FORGE_REPO_URL"] = str(self.tmp / "nao-existe.git")
        self.stop(D3)
        self.assertEqual(self.medida(), [])

    def test_a_medida_grava_o_aviso_e_o_alcance(self):
        self.parado_em(D2)
        self.assertEqual(self.medida(), [f"{NOVA} · {D0} · {D2} · sem-atalho · -"])
        estado = self.proj / ".forge/run/versao-parada"
        anterior = json.loads(estado.read_text(encoding="utf-8"))
        estado.write_text(json.dumps({**anterior, "versao": VERSAO}), encoding="utf-8")  # a sessão alcançou a versão vista
        self.stop(D3)
        self.assertEqual(self.medida()[-1], f"{VERSAO} · {D0} · {D2} · sem-atalho · {D3}")


# I-130 e I-153 (v049 E1.215): `dentro_do_claude` sem mock, nos pontos de uso (o `forge atualizar` e a limpeza do cache do
# `forge doutor`), com processos de verdade. O pai do processo testado recebe o nome (`prctl`) de `bwrap`, `claude` ou outro: o
# dentro não depende de a suíte rodar no sandbox, e o fora corta a subida no próprio teste pelo `sem_claude_ancestral` (o que
# está acima do teste, o sandbox ou o `claude` que roda a suíte, não conta). No sandbox do Bash o /proc pode ser de outro
# namespace de pid: o `getppid` dá um pid que lá não existe, e só a subida a partir de /proc/self acha o bwrap (I-130).
LANCADOR = RAIZ / "tests" / "sem_claude_ancestral.py"
PAI_COM_NOME = ("import ctypes, subprocess, sys; ctypes.CDLL(None).prctl(15, sys.argv[1].encode(), 0, 0, 0); "  # PR_SET_NAME: o comm do pai
       "r = subprocess.run(sys.argv[2:], stdin=subprocess.DEVNULL, capture_output=True, text=True); "
       "sys.stdout.write(r.stdout); sys.stderr.write(r.stderr); sys.exit(r.returncode)")
FLATPAK = "app Flatpak"  # o trecho da saída do dono num terminal Flatpak (I-153)


def sem_variaveis_do_claude(**extra):
    """O ambiente sem as variáveis do Claude Code (a subida dos processos é que decide) nem a cópia da sessão."""
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_PLUGIN_ROOT")}
    env.update(extra)
    return env


def sob(nome, comando, env):
    """Roda `comando` como filho de um processo chamado `nome`, filho deste teste."""
    return subprocess.run([sys.executable, "-I", "-c", PAI_COM_NOME, nome, *map(str, comando)], env=env, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=60)


def pelo_lancador(script, *args):
    """O `script` com a subida cortada neste teste: fora do Claude, salvo o que estiver entre o teste e o script."""
    return [sys.executable, "-I", LANCADOR, "--ate", os.getpid(), script, *args]


class DentroSubidaDeVerdade(unittest.TestCase):
    MOTIVO = "import sys; sys.path.insert(0, sys.argv[1]); import forge_versoes; print(forge_versoes.motivo_dentro_do_claude())"

    def motivo(self, nome):
        r = sob(nome, [sys.executable, "-I", "-c", self.MOTIVO, RAIZ / "bin"], sem_variaveis_do_claude())
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_pai_bwrap_ou_claude_conta_sem_as_variaveis(self):
        self.assertEqual(self.motivo("bwrap"), "bwrap")
        self.assertEqual(self.motivo("claude"), "claude")


class DentroNoAtualizar(unittest.TestCase):
    def atualizar(self, nome):
        return sob(nome, pelo_lancador(RAIZ / "bin" / "forge-atualizar"), sem_variaveis_do_claude())

    def test_dentro_pelo_bwrap_recusa_e_diz_a_saida_do_flatpak(self):
        r = self.atualizar("bwrap")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("isto é com você, não com o Claude", r.stderr)
        self.assertIn(FLATPAK, r.stderr)
        self.assertIn("fora do Flatpak", r.stderr)

    def test_dentro_pelo_claude_recusa_sem_falar_de_flatpak(self):
        r = self.atualizar("claude")
        self.assertIn("isto é com você, não com o Claude", r.stderr)
        self.assertNotIn(FLATPAK, r.stderr)

    def test_fora_passa_da_recusa(self):  # sem terminal e sem --sim: para no passo seguinte, o da confirmação
        r = self.atualizar("terminal")
        self.assertNotIn("não com o Claude", r.stderr)
        self.assertIn("rode num terminal", r.stderr)


class DentroNaLimpezaDoCache(unittest.TestCase):
    """O ponto de uso de bin/forge-doutor (`conferir_cache`): dentro, só o aviso; fora, o conserto oferecido."""
    DRIVER = ("import importlib.machinery, importlib.util, sys\n"
              "carga = importlib.machinery.SourceFileLoader('forge_doutor', sys.argv[1])\n"
              "doutor = importlib.util.module_from_spec(importlib.util.spec_from_loader('forge_doutor', carga))\n"
              "carga.exec_module(doutor)\n"
              "for p in doutor.conferir_cache():\n"
              "    print(('conserto ' if p.conserto else 'aviso ') + p.texto)\n")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-dentro-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        forge = self.tmp / "casa" / ".claude" / "plugins" / "cache" / "mkt" / "forge"
        for v in ("0.40.0", "0.41.0", "0.42.0", "0.43.0"):
            (forge / v / ".claude-plugin").mkdir(parents=True)
            (forge / v / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "forge", "version": v}), encoding="utf-8")
        dados = {"version": 2, "plugins": {"forge@mkt": [{"installPath": str(forge / "0.41.0")}]}}
        (forge.parents[2] / "installed_plugins.json").write_text(json.dumps(dados), encoding="utf-8")
        self.velha = forge / "0.40.0"
        self.bin = self.tmp / "bin"  # o lançador corta a subida no módulo ao lado do script
        self.bin.mkdir()
        (self.bin / "forge_versoes.py").symlink_to(RAIZ / "bin" / "forge_versoes.py")
        (self.bin / "driver.py").write_text(self.DRIVER, encoding="utf-8")

    def cache(self, nome):
        r = sob(nome, pelo_lancador(self.bin / "driver.py", RAIZ / "bin" / "forge-doutor"),
                sem_variaveis_do_claude(HOME=str(self.tmp / "casa")))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.velha.is_dir())  # ninguém apaga sem o "s"
        linhas = r.stdout.strip().splitlines()
        self.assertEqual(len(linhas), 1, r.stdout)
        return linhas[0]

    def test_dentro_pelo_bwrap_so_avisa_e_diz_a_saida_do_flatpak(self):
        linha = self.cache("bwrap")
        self.assertTrue(linha.startswith("aviso "), linha)
        self.assertIn("fora do Claude", linha)
        self.assertIn(FLATPAK, linha)

    def test_dentro_pelo_claude_so_avisa_sem_falar_de_flatpak(self):
        linha = self.cache("claude")
        self.assertTrue(linha.startswith("aviso "), linha)
        self.assertNotIn(FLATPAK, linha)

    def test_fora_oferece_o_conserto(self):
        linha = self.cache("terminal")
        self.assertTrue(linha.startswith("conserto "), linha)
        self.assertIn("0.40.0", linha)


class HookComTravaFingida:
    """O `hook` do doutor no mesmo processo: `run()` numa pasta temporária, `trava()` que só marca se está dentro (V1.2d)."""
    def __init__(self, run):
        self._run, self.travado, self.erros = run, False, []

    def run(self):
        return self._run

    @contextlib.contextmanager
    def trava(self):
        self.travado = True
        try:
            yield
        finally:
            self.travado = False

    def registrar_erro(self, erro):
        self.erros.append(erro)


class RegistroDeAbertura(unittest.TestCase):
    """FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1a: o registro `abertura` contra os ataques V1.2 e V1.3 da lista v2 da segurança.
    O relógio entra pela troca de `doutor.agora_utc`; o `FORGE_HOJE` fica de pé, longe da data esperada, em todos os casos (D3)."""
    EM = "2026-12-21T05:06:07"

    def setUp(self):
        sys.path.insert(0, str(RAIZ / "hooks"))
        import doutor
        self.d = doutor
        self.tmp = Path(tempfile.mkdtemp(prefix="abertura-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.run_ = self.tmp / "run"
        self.run_.mkdir()
        self.hook = HookComTravaFingida(self.run_)
        self.relogio(self.EM)
        for alvo in (unittest.mock.patch.object(doutor, "agora_utc", lambda: self.agora),
                     unittest.mock.patch.dict(os.environ, {"FORGE_HOJE": "2000-01-01"})):
            alvo.start()
            self.addCleanup(alvo.stop)

    def relogio(self, texto):
        self.agora = time.strptime(texto, "%Y-%m-%dT%H:%M:%S")

    def cache(self, ultima):
        (self.run_ / "versao-nova").write_text(json.dumps({"ultima": ultima}), encoding="utf-8")

    def plantar(self, dados):
        (self.run_ / "abertura").write_text(json.dumps(dados), encoding="utf-8")

    def abertura(self):
        return json.loads((self.run_ / "abertura").read_text(encoding="utf-8"))

    def aberta_em(self, ultima_vista, atras_desde=None):
        return {"em": self.EM, "versao": VERSAO, "ultima_vista": ultima_vista, "atras_desde": atras_desde}

    def test_sessao_nova_sem_cache_grava_abertura(self):  # legítimo
        self.d.gravar_abertura(self.hook)
        self.assertEqual(self.abertura(), self.aberta_em(None))
        self.cache("0.50.1")
        self.d.gravar_abertura(self.hook)
        self.assertEqual(self.abertura(), self.aberta_em("0.50.1"))

    def test_v1_2c_cache_ausente_regrava_inteiro_sem_herdar_o_antigo(self):
        self.plantar({"em": "2026-12-01T00:00:00", "versao": "0.1.0", "ultima_vista": "0.50.0", "atras_desde": "2026-12-01",
                      "patch_sem_guarda": True})
        self.d.gravar_abertura(self.hook)
        self.assertEqual(self.abertura(), self.aberta_em(None))

    def test_v1_3b_atras_desde_gravado_uma_vez_so(self):
        self.plantar(self.aberta_em("0.50.0"))
        for dia, ultima in (("2026-12-21", "0.50.1"), ("2026-12-22", "0.50.2"), ("2026-12-23", "0.50.3")):
            self.relogio(dia + "T10:00:00")
            self.cache(ultima)
            self.d.marcar_atras_desde(self.hook)
            self.assertEqual(self.abertura(), self.aberta_em("0.50.0", "2026-12-21"), dia)

    def test_d3_forge_hoje_nao_muda_em_nem_atras_desde(self):
        self.assertEqual(os.environ["FORGE_HOJE"], "2000-01-01")
        self.relogio("2026-12-24T23:59:59")
        self.cache("0.50.0")
        self.d.gravar_abertura(self.hook)
        self.cache("0.50.1")
        self.d.marcar_atras_desde(self.hook)
        self.assertEqual((self.abertura()["em"], self.abertura()["atras_desde"]), ("2026-12-24T23:59:59", "2026-12-24"))

    def test_sem_versao_acima_da_vista_nao_marca(self):
        for vista, ultima in (("0.50.1", "0.50.1"), (None, "0.50.1"), ("0.50.0", None)):
            self.plantar(self.aberta_em(vista))
            if ultima:
                self.cache(ultima)
            else:
                (self.run_ / "versao-nova").unlink()
            self.d.marcar_atras_desde(self.hook)
            self.assertEqual(self.abertura(), self.aberta_em(vista), (vista, ultima))

    def test_v1_2d_stop_nao_grava_sobre_a_abertura_de_outra_sessao(self):
        self.plantar(self.aberta_em("0.50.0"))  # sessão A
        outra = {"em": "2026-12-21T06:00:00", "versao": VERSAO, "ultima_vista": "0.50.1", "atras_desde": None}

        def sessao_b_abre_no_meio(hook):  # trava fingida: o SessionStart de B grava entre a leitura e a gravação do Stop de A
            self.plantar(outra)
            return {"ultima": "0.50.1"}
        with unittest.mock.patch.object(self.d, "ler_cache_versao", sessao_b_abre_no_meio):
            self.d.marcar_atras_desde(self.hook)
        self.assertEqual(self.abertura(), outra)

    def test_v1_2d_stop_nao_recria_a_abertura_apagada_no_meio(self):
        self.plantar(self.aberta_em("0.50.0"))

        def regravacao_de_b_falha_no_meio(hook):  # V1.2e-b de outra sessão apaga o registro entre a leitura e a gravação
            (self.run_ / "abertura").unlink()
            return {"ultima": "0.50.1"}
        with unittest.mock.patch.object(self.d, "ler_cache_versao", regravacao_de_b_falha_no_meio):
            try:  # o principal só segura OSError: outra exceção derrubaria o resto do Stop, e aqui vira falha do teste
                self.d.marcar_atras_desde(self.hook)
            except Exception as erro:  # noqa: BLE001
                self.fail(f"o Stop caiu com o registro apagado no meio: {erro!r}")
        self.assertFalse(os.path.lexists(self.run_ / "abertura"))

    def test_v1_2d_le_e_grava_dentro_da_trava(self):
        vistos, gravar = [], self.d.gravar_json

        def gravar_vendo_a_trava(caminho, dados):
            if dados is not None:  # o `null` que anula o registro velho vem antes da trava (E1.3554)
                vistos.append((caminho.name, self.hook.travado))
            gravar(caminho, dados)
        self.cache("0.50.0")
        with unittest.mock.patch.object(self.d, "gravar_json", gravar_vendo_a_trava):
            self.d.gravar_abertura(self.hook)
            self.cache("0.50.1")
            self.d.marcar_atras_desde(self.hook)
        self.assertEqual(vistos, [("abertura", True), ("abertura", True)])

    def test_v1_2b_nao_segue_link_ao_ler_nem_ao_gravar(self):
        alvo = self.tmp / "docs-x.json"
        forjado = json.dumps(self.aberta_em("0.0.1"))
        alvo.write_text(forjado, encoding="utf-8")
        (self.run_ / "abertura").symlink_to(alvo)
        self.cache("0.50.1")
        self.d.marcar_atras_desde(self.hook)  # o Stop não lava o forjado num arquivo comum com `atras_desde`
        self.assertTrue((self.run_ / "abertura").is_symlink())
        self.d.gravar_abertura(self.hook)
        self.assertFalse((self.run_ / "abertura").is_symlink())
        self.assertEqual(alvo.read_text(encoding="utf-8"), forjado)
        self.assertEqual(self.abertura(), self.aberta_em("0.50.1"))

    def test_registro_fora_da_forma_nao_e_regravado_pelo_stop(self):
        self.cache("0.50.1")
        for texto in ('["0.50.0"]', json.dumps(self.aberta_em("0.50.0")) + " " * 5000, "null", ""):
            (self.run_ / "abertura").write_text(texto, encoding="utf-8")
            self.d.marcar_atras_desde(self.hook)
            self.assertEqual((self.run_ / "abertura").read_text(encoding="utf-8"), texto)

    def test_v1_2e_b_falha_ao_regravar_apaga_o_registro_velho_e_vai_ao_log(self):
        self.plantar(self.aberta_em("0.50.0"))
        with unittest.mock.patch.object(self.d, "gravar_json", side_effect=OSError("disco cheio")):
            self.d.gravar_abertura(self.hook)
        self.assertFalse(os.path.lexists(self.run_ / "abertura"))
        self.assertEqual([str(e) for e in self.hook.erros], ["disco cheio"])

    def ao_pedir_a_trava(self, acao):
        """`acao()` roda quando o doutor pede a trava, antes de entrar nela (E1.3554)."""
        trava = self.hook.trava

        def pedir():
            acao()
            return trava()
        self.hook.trava = pedir

    def test_registro_que_e_link_perde_so_o_nome_antes_da_trava(self):  # E1.3554
        alvo, registro, vistos = self.tmp / "docs-x.json", self.run_ / "abertura", []
        alvo.write_text("alvo", encoding="utf-8")
        registro.symlink_to(alvo)
        self.ao_pedir_a_trava(lambda: vistos.append((registro.is_symlink(), registro.read_text(encoding="utf-8"))))
        self.d.gravar_abertura(self.hook)
        self.assertEqual(vistos, [(False, "null\n")])
        self.assertEqual(alvo.read_text(encoding="utf-8"), "alvo")
        self.assertEqual(self.abertura(), self.aberta_em(None))

    def test_registro_anulado_fica_no_disco_e_vale_como_ausente(self):  # E1.3554: sem o nome, o sandbox o criaria vazio e 0444
        vistos = []
        self.plantar(self.aberta_em("0.50.0", "2026-12-21"))
        self.ao_pedir_a_trava(lambda: vistos.append((self.abertura(), self.d.ler_abertura(self.hook))))
        with unittest.mock.patch.object(self.d, "ler_cache_versao", side_effect=OSError("cache ilegível")):
            self.d.gravar_abertura(self.hook)
        self.assertEqual((vistos, self.abertura()), ([(None, None)], None))

    def test_registro_e_anulado_antes_do_import_que_falha(self):  # E1.3554, G5 da segurança
        self.plantar(self.aberta_em("0.50.0"))
        with unittest.mock.patch.dict(sys.modules, {"forge_versoes": None}), self.assertRaises(ImportError):
            self.d.gravar_abertura(self.hook)
        self.assertIsNone(self.abertura())

    def test_registro_ausente_ou_que_nao_sai_nao_derruba_e_a_gravacao_segue(self):  # E1.3554
        gravar, vistos = self.d.gravar_json, []

        def sem_null(caminho, dados):
            if dados is None:
                raise OSError("disco cheio")
            gravar(caminho, dados)
        self.ao_pedir_a_trava(lambda: vistos.append(os.path.lexists(self.run_ / "abertura")))
        with unittest.mock.patch.object(self.d, "gravar_json", sem_null):
            self.plantar(self.aberta_em("0.50.0"))
            self.d.gravar_abertura(self.hook)  # o `null` que não grava apaga o registro velho
            self.assertEqual((vistos, self.abertura()), ([False], self.aberta_em(None)))
            for erro in (FileNotFoundError("ausente"), PermissionError("pasta que não deixa apagar")):
                with self.subTest(erro=str(erro)), unittest.mock.patch.object(self.d.os, "unlink", side_effect=erro) as apagar:
                    self.plantar(self.aberta_em("0.50.0"))
                    self.d.gravar_abertura(self.hook)
                    apagar.assert_called_once_with(self.run_ / "abertura")
                    self.assertEqual((self.abertura(), self.hook.erros), (self.aberta_em(None), []))

    def test_registro_que_volta_antes_da_trava_sai_se_a_gravacao_falha(self):  # E1.3554
        # o Stop de outra sessão, dono da trava, regrava o velho depois que este SessionStart o anulou
        self.ao_pedir_a_trava(lambda: self.plantar(self.aberta_em("0.50.0", "2026-12-21")))
        with unittest.mock.patch.object(self.d, "gravar_json", side_effect=OSError("disco cheio")):
            self.d.gravar_abertura(self.hook)
        self.assertFalse(os.path.lexists(self.run_ / "abertura"))

    def test_registro_que_volta_antes_da_trava_nao_e_herdado(self):  # V1.2c com a volta da E1.3554
        self.ao_pedir_a_trava(lambda: self.plantar({**self.aberta_em("0.50.0", "2026-12-21"), "patch_sem_guarda": True}))
        self.d.gravar_abertura(self.hook)
        self.assertEqual(self.abertura(), self.aberta_em(None))


class PatchSemGuardaNoCache(unittest.TestCase):
    """FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1b2: `patch_sem_guarda` em `versao-nova` nasce só da consulta do dia (V1.1b a V1.1f).
    Rede fingida em `forge_versoes.rodar_git`; o dia entra pela troca de `doutor.hoje`, com o `FORGE_HOJE` longe dele (D3)."""
    ONTEM, DIA, URL = "2026-12-21", "2026-12-22", "https://forge.exemplo.test/f"
    ATUAL, ULTIMA = "0.50.0", "0.50.2"
    LIXO = (None, True, "x", (), (True,), (1, None), ("sim", None), (True, "erro"), (False, None), (True, None, None))

    def setUp(self):
        sys.path.insert(0, str(RAIZ / "hooks"))
        sys.path.insert(0, str(RAIZ / "bin"))
        import doutor
        import forge_versoes
        self.d, self.fv = doutor, forge_versoes
        self.tmp = Path(tempfile.mkdtemp(prefix="patch-sem-guarda-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.hook = HookComTravaFingida(self.tmp)
        self.relogio, self.demora, self.consultas = 100.0, 0.0, []
        self.rede = self.tags("0.50.1", "0.50.2", marcas=("0.50.1", "0.50.2"))
        ambiente = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "FORGE_HOJE": "2000-01-01", "FORGE_REPO_URL": self.URL}
        self.trocar(unittest.mock.patch.dict(os.environ, ambiente, clear=True))
        self.trocar(unittest.mock.patch.object(doutor, "hoje", lambda: self.DIA))
        self.trocar(unittest.mock.patch.object(doutor.time, "monotonic", lambda: self.relogio))
        self.trocar(unittest.mock.patch.object(forge_versoes, "versao_do_plugin", lambda: self.ATUAL))
        self.trocar(unittest.mock.patch.object(forge_versoes, "rodar_git", self.rodar_git))

    def trocar(self, alvo):
        alvo.start()
        self.addCleanup(alvo.stop)

    @staticmethod
    def tags(*versoes, marcas=()):
        """A saída de um `ls-remote`: cada versão num sha, e a marca no mesmo sha da tag."""
        refs = [(v, f"refs/tags/v{v}") for v in versoes] + [(v, f"refs/tags/sem-guarda/v{v}") for v in marcas]
        return 0, "\n".join(f"{int(v.replace('.', '')):040x}\t{ref}" for v, ref in refs)

    def rodar_git(self, args, limite):
        self.assertFalse(self.hook.travado, "rede dentro da trava")
        self.consultas.append((args[args.index("--") + 1], limite))
        self.relogio += self.demora
        return self.rede

    def plantar(self, **campos):
        registro = {"data": self.ONTEM, "texto": "saiu", "defasado": True, "atual": self.ATUAL, "ultima": "0.50.1",
                    "avisado": True, "patch_sem_guarda": True, **campos}
        (self.tmp / "versao-nova").write_text(json.dumps(registro), encoding="utf-8")
        return registro

    def cache(self):
        return json.loads((self.tmp / "versao-nova").read_text(encoding="utf-8"))

    def stop(self):
        texto = self.d.aviso_de_versao_nova(self.hook)
        return texto, self.cache()

    def test_patch_sem_guarda_true_no_registro_novo_com_a_marca_completa(self):  # legítimo
        texto, cache = self.stop()
        self.assertIn(self.ULTIMA, texto)
        self.assertEqual(cache, {"data": self.DIA, "texto": texto, "defasado": True, "atual": self.ATUAL, "ultima": self.ULTIMA,
                                 "patch_sem_guarda": True, "avisado": True})

    def test_patch_sem_guarda_consulta_o_mesmo_endereco_da_versao(self):
        self.stop()
        self.assertEqual([url for url, _ in self.consultas], [self.URL, self.URL])

    def test_patch_sem_guarda_divide_o_limite_de_rede_com_a_consulta_da_versao(self):  # o Stop inteiro tem 10 s
        self.demora = 2.0
        self.stop()
        self.assertEqual([limite for _, limite in self.consultas], [self.d.LIMITE_REDE, self.d.LIMITE_REDE - 2.0])

    def test_patch_sem_guarda_false_sem_marca_valida_em_todo_o_intervalo(self):  # V1.1b a V1.1e, até o cache
        duas = ("0.50.1", "0.50.2")
        _, completa = self.tags(*duas, marcas=duas)
        casos = {
            "V1.1b nome com prefixo": trocar(completa, "refs/tags/sem-guarda/v0.50.2", "refs/tags/x/refs/tags/sem-guarda/v0.50.2"),
            "V1.1b zero à esquerda": trocar(completa, "sem-guarda/v0.50.2", "sem-guarda/v0.50.02"),
            "V1.1c outro sha": trocar(completa, f"{502:040x}\trefs/tags/sem", f"{999:040x}\trefs/tags/sem"),
            "V1.1c anotada": completa + f"\n{777:040x}\trefs/tags/v0.50.2^{{}}",
            "V1.1d buraco": self.tags(*duas, marcas=duas[1:])[1],
            "V1.1d sem a ultima": self.tags(*duas, marcas=duas[:1])[1],
            "V1.1e marca sem tag": self.tags(*duas, marcas=("0.50.1", "9.9.9"))[1],
        }
        for caso, saida in casos.items():
            with self.subTest(caso):
                self.assertNotEqual(saida, completa)
                self.plantar()
                self.rede = (0, saida)
                cache = self.stop()[1]
                self.assertEqual((cache["data"], cache["ultima"], cache["patch_sem_guarda"]), (self.DIA, self.ULTIMA, False))

    def test_patch_sem_guarda_false_se_a_ultima_muda_entre_as_duas_consultas(self):
        """V1.1d (c), a sonda S1 dos pareceres do PR 1656:
        1.ª saída: v0.50.1 e v0.50.2 com marca, v0.50.3 sem; 2.ª saída: a mesma sem a v0.50.3; atual 0.50.0"""
        duas = ("0.50.1", "0.50.2")
        saidas = [self.tags(*duas, "0.50.3", marcas=duas), self.tags(*duas, marcas=duas)]
        with unittest.mock.patch.object(self.fv, "rodar_git", side_effect=saidas) as rede:
            cache = self.stop()[1]
        self.assertEqual(rede.call_count, 2)
        self.assertEqual((cache["ultima"], cache["defasado"], cache["patch_sem_guarda"]), ("0.50.3", True, False))

    def test_patch_sem_guarda_de_ontem_nao_passa_pela_consulta_desligada(self):  # V1.1f
        self.plantar()
        os.environ["FORGE_VERIFICAR_VERSAO"] = "0"
        cache = self.stop()[1]
        self.assertEqual((cache["data"], cache["consulta"], cache["defasado"], cache["ultima"]), (self.DIA, "desligada", True, "0.50.1"))
        self.assertIs(cache["patch_sem_guarda"], False)
        self.assertEqual(self.consultas, [])

    def test_patch_sem_guarda_de_ontem_nao_passa_pela_consulta_que_falha(self):  # V1.1f
        self.plantar()
        self.rede = (128, "fatal")
        cache = self.stop()[1]
        self.assertEqual((cache["data"], cache["defasado"], cache["ultima"]), (self.ONTEM, True, "0.50.1"))
        self.assertIn("falhou_em", cache)
        self.assertIs(cache["patch_sem_guarda"], False)

    def test_patch_sem_guarda_false_em_dia_sem_segunda_consulta(self):
        self.plantar()
        self.rede = self.tags(self.ATUAL, marcas=(self.ATUAL,))
        with unittest.mock.patch.object(self.fv, "patch_sem_guarda", return_value=(True, None)):
            cache = self.stop()[1]
        self.assertEqual((cache["defasado"], cache["patch_sem_guarda"]), (False, False))
        self.assertEqual(len(self.consultas), 1)

    def test_patch_sem_guarda_do_dia_nao_muda_na_segunda_sessao(self):
        primeira = self.stop()[1]
        self.rede = self.tags("0.50.1", "0.50.2", "0.50.3")
        self.assertEqual(self.stop(), (None, primeira))
        self.assertEqual(len(self.consultas), 2)

    def test_patch_sem_guarda_do_dia_segue_igual_ao_marcar_o_aviso(self):
        for valor in (True, False):
            registro = self.plantar(data=self.DIA, avisado=False, patch_sem_guarda=valor)
            self.assertEqual(self.stop(), ("saiu", {**registro, "avisado": True}), valor)

    def test_patch_sem_guarda_e_o_da_sessao_que_gravou_primeiro(self):
        for valor in (True, False):  # outra sessão grava o registro de hoje enquanto esta espera a rede
            self.plantar()
            outra, consultar = [], self.fv.consultar_versao

            def consulta_lenta(limite):
                outra.append(self.plantar(data=self.DIA, ultima=self.ULTIMA, patch_sem_guarda=valor))
                return consultar(limite)
            self.rede = self.tags("0.50.1", "0.50.2", marcas=() if valor else ("0.50.1", "0.50.2"))
            with unittest.mock.patch.object(self.fv, "consultar_versao", consulta_lenta):
                self.assertEqual(self.stop(), (None, outra[0]), valor)

    def test_patch_sem_guarda_que_levanta_ou_devolve_lixo_grava_false(self):
        for caso in (ValueError("ruim"), RuntimeError("pior"), *self.LIXO):
            with self.subTest(repr(caso)):
                self.plantar()
                self.hook.erros.clear()
                troca = {"side_effect": caso} if isinstance(caso, Exception) else {"return_value": caso}
                with unittest.mock.patch.object(self.fv, "patch_sem_guarda", **troca):
                    texto, cache = self.stop()
                self.assertIn(self.ULTIMA, texto)  # o aviso da versão nova sai do mesmo jeito
                self.assertEqual((cache["data"], cache["defasado"]), (self.DIA, True))
                if isinstance(caso, Exception):
                    self.assertEqual(self.hook.erros, [caso])  # vai ao `erros.log`
                self.assertIs(cache["patch_sem_guarda"], False)


class AberturaPeloHook(Base):
    """V1.3e: todo `source` do SessionStart regrava `abertura` pelo hook de verdade (python -I, ambiente da Base)."""
    def hook(self, evento, extra=None, antes=""):
        """`antes`: linhas de Python entre o `import doutor` e a execução do hook, para o caso que troca uma função."""
        entrada = {"hook_event_name": evento, "session_id": "s1", "cwd": str(self.proj), **(extra or {})}
        codigo = f"import sys; sys.path.insert(0, sys.argv[1]); import doutor\n{antes}\ndoutor.executar('doutor', doutor.principal)"
        return subprocess.run([sys.executable, "-I", "-c", codigo, str(HOOK.parent)], input=json.dumps(entrada), env=self.env,
                              cwd=self.proj, capture_output=True, text=True, timeout=30)

    def run_com_registro_velho(self):
        run = self.proj / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        (run / "abertura").write_text(json.dumps({"em": "2026-12-01T00:00:00", "versao": VERSAO, "ultima_vista": "0.0.1",
                                                  "atras_desde": None}), encoding="utf-8")
        return run

    def conferir_anulado(self, run, erro):
        """O SessionStart sai com 0, o registro velho virou `null` e o `erro` foi ao erros.log (prova de que a falha aconteceu)."""
        r = self.hook("SessionStart", {"source": "startup"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(erro, (run / "erros.log").read_text(encoding="utf-8"))
        self.assertEqual((run / "abertura").read_text(encoding="utf-8"), "null\n")

    def test_pasta_de_estado_que_falha_ao_ser_resolvida_nao_segura_o_registro_velho(self):  # E1.3735, A1 da segurança
        run = self.run_com_registro_velho()
        (run / ".gitignore").symlink_to(run / "ausente" / "x")  # o `run()` falha ao criá-lo, com a pasta no lugar
        self.conferir_anulado(run, "FileNotFoundError")

    def test_erro_nos_caminhos_da_sessao_nao_segura_o_registro_velho(self):  # E1.3735, A2 da segurança
        run = self.run_com_registro_velho()
        pasta = self.tmp / "ferramentas"
        pasta.mkdir()
        pasta.chmod(0o755)
        self.escrever(".forge/config.json", json.dumps({"caminhos_extra": [str(pasta)]}))
        self.env["CLAUDE_ENV_FILE"] = str(pasta)  # pasta no lugar do arquivo de ambiente
        self.conferir_anulado(run, "IsADirectoryError")

    def test_falha_so_no_registro_de_abertura_nao_derruba_o_diagnostico(self):  # E1.3735, A1 do review e do QA
        run = self.proj / ".forge" / "run"
        r = self.hook("SessionStart", {"source": "startup"}, antes=(
            "def falha(hook):\n    raise OSError('só o registro de abertura')\ndoutor.gravar_abertura = falha"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("só o registro de abertura", (run / "erros.log").read_text(encoding="utf-8"))
        self.assertTrue((run / "doutor").is_file(), "o cache do diagnóstico não saiu")
        self.assertEqual(json.loads((run / "doutor").read_text(encoding="utf-8"))["data"], HOJE)

    def test_v1_3e_todo_source_regrava_sem_tolerancia(self):
        run = self.proj / ".forge" / "run"
        r = self.hook("SessionStart", {"source": "startup"})
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)
        abertura = json.loads((run / "abertura").read_text(encoding="utf-8"))
        self.assertEqual((abertura["versao"], abertura["ultima_vista"], abertura["atras_desde"]), (VERSAO, None, None))
        self.assertRegex(abertura["em"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
        for n, source in enumerate(("resume", "compact", "clear"), start=1):
            ultima = f"99.0.{n}"
            (run / "versao-nova").write_text(json.dumps({"ultima": ultima}), encoding="utf-8")
            (run / "abertura").write_text(json.dumps({**abertura, "ultima_vista": "0.0.1", "atras_desde": "2026-12-01"}),
                                          encoding="utf-8")
            self.hook("SessionStart", {"source": source})
            novo = json.loads((run / "abertura").read_text(encoding="utf-8"))
            self.assertEqual((novo["ultima_vista"], novo["atras_desde"]), (ultima, None), source)

    # A1 da segurança no #1640. O nome diz "apaga", mas desde a E1.3554 o registro é anulado (`null`); renomear pede o `afrouxa-regra`
    def test_v1_2e_b_trava_que_nao_abre_apaga_o_registro_velho(self):
        run = self.proj / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        (run / ".trava").mkdir()
        (run / "abertura").write_text(json.dumps({"em": "2026-12-01T00:00:00", "versao": VERSAO, "ultima_vista": "0.0.1",
                                                  "atras_desde": None}), encoding="utf-8")
        r = self.hook("SessionStart", {"source": "startup"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((run / "abertura").read_text(encoding="utf-8"), "null\n")  # anulado, sem o arquivo sumir (E1.3554)
        self.assertIn("IsADirectoryError", (run / "erros.log").read_text(encoding="utf-8"))

    def abrir_com_a_trava_presa(self, run):
        """E1.3554: planta o registro velho e roda o SessionStart, que para na trava. Volta quando o registro muda, o hook acaba ou
        passa o limite de 15 s; o processo morre no fim do teste."""
        velho = json.dumps({"em": "2026-12-01T00:00:00", "versao": VERSAO, "ultima_vista": "0.0.1", "atras_desde": None})
        (run / "abertura").write_text(velho, encoding="utf-8")
        entrada = {"hook_event_name": "SessionStart", "session_id": "s1", "cwd": str(self.proj), "source": "startup"}
        codigo = "import sys; sys.path.insert(0, sys.argv[1]); import doutor; doutor.executar('doutor', doutor.principal)"
        p = subprocess.Popen([sys.executable, "-I", "-c", codigo, str(HOOK.parent)], stdin=subprocess.PIPE,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=self.env, cwd=self.proj)
        self.addCleanup(p.wait, 30)
        self.addCleanup(p.kill)
        p.stdin.write(json.dumps(entrada).encode())
        p.stdin.close()
        limite = time.monotonic() + 15
        while (run / "abertura").read_text(encoding="utf-8") == velho and p.poll() is None and time.monotonic() < limite:
            time.sleep(0.05)
        return p

    def conferir_parado_na_trava(self, p, run):
        """O registro velho virou `null` e segue assim: sem parar na trava, o hook gravaria o novo logo depois."""
        for _ in range(2):
            self.assertEqual((run / "abertura").read_text(encoding="utf-8"), "null\n", "o registro velho ficou, ou o hook não parou")
            self.assertIsNone(p.poll(), "o hook não parou na trava")
            time.sleep(0.5)

    def test_trava_presa_por_outro_processo_nao_segura_o_registro_velho(self):  # E1.3554
        import fcntl
        run = self.proj / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        with open(run / ".trava", "a", encoding="utf-8") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            p = self.abrir_com_a_trava_presa(run)
            self.conferir_parado_na_trava(p, run)
        self.assertEqual(p.wait(30), 0)
        self.assertIsNone(json.loads((run / "abertura").read_text(encoding="utf-8"))["ultima_vista"])

    def test_trava_que_e_fila_nao_segura_o_registro_velho(self):  # E1.3554
        run = self.proj / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        os.mkfifo(run / ".trava")
        self.conferir_parado_na_trava(self.abrir_com_a_trava_presa(run), run)

    def test_stop_com_registro_fora_da_forma_nao_toca_nem_cai(self):  # A1 do review no #1640: pelo principal
        run = self.proj / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        (run / "versao-nova").write_text(json.dumps({"ultima": "99.0.1"}), encoding="utf-8")
        alvo = self.tmp / "forjado.json"
        alvo.write_text(json.dumps({"em": "2026-12-01T00:00:00", "versao": VERSAO, "ultima_vista": "0.0.1",
                                    "atras_desde": None}), encoding="utf-8")
        for caso in ("link", '["0.0.1"]', "null"):
            (run / "abertura").unlink(missing_ok=True)
            (run / "erros.log").unlink(missing_ok=True)
            if caso == "link":
                (run / "abertura").symlink_to(alvo)
            else:
                (run / "abertura").write_text(caso, encoding="utf-8")
            r = self.hook("Stop")
            self.assertEqual(r.returncode, 0, r.stderr)
            if caso == "link":
                self.assertTrue((run / "abertura").is_symlink(), caso)
            else:
                self.assertEqual((run / "abertura").read_text(encoding="utf-8"), caso)
            log = run / "erros.log"
            self.assertEqual(log.read_text(encoding="utf-8") if log.exists() else "", "", caso)


if __name__ == "__main__":
    unittest.main()
