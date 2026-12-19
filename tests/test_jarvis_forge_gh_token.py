"""GH-TOKEN-NO-TMUX (v049, E1.2818): o `jarvis-forge` passa o GH_TOKEN do login do `gh` só ao `claude`, sem argv, sem ambiente do
tmux, sem arquivo e sem filho de terceiros. Casos de abuso CA1 a CA9 de
docs/security/ameacas/v049-jarvis-forge-gh-token-no-tmux.md. O sandbox recusa o socket do tmux: `tmux`, `gh`, `claude`, `git`,
`forge-copia`, `forge-check` e `forge-sempre-atual` são falsos no PATH; o token é uma sentinela, nunca um valor real.
Rodar: python3 -m unittest tests.test_jarvis_forge_gh_token
"""
import hashlib
import os
import pty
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
from test_jarvis_forge_limpeza import COPIA_FALSA, GIT_FALSO  # noqa: E402

SENTINELA = "SENTINELA-GH-7f3a9c"
# origin sem URL: depois da leitura do token, o git falso responde vazio ao remote get-url quando STUB_SEM_ORIGEM está definido
GIT_SEM_ORIGEM = '[ -z "${STUB_SEM_ORIGEM:-}" ] || ! grep -q "^gh auth token" "$REGISTRO_GH" 2>/dev/null || case "$*" in *"$HOME/Forge remote get-url"*) echo; exit 0 ;; esac\n' + GIT_FALSO
# o sleep falso só registra (o teste da pausa não espera 3 s de verdade)
SLEEP_FALSO = 'echo "sleep $*" >> "$REGISTRO_GH"\nexit 0'
HASH = hashlib.sha256(SENTINELA.encode()).hexdigest()
# registra o argv (um por linha, com marca de fim) e, na sessão nova, reentra como o tmux real: ambiente só do servidor
TMUX_FALSO = """printf '%s\\n' "$*" >> "$REGISTRO_TMUX"
case "${1:-}" in
  has-session) [ -n "${STUB_SESSAO_ABERTA:-}" ]; exit $? ;;
  new-session)
    [ -n "${STUB_SESSAO_ABERTA:-}" ] && exit 0
    servidor=(PATH="$PATH" HOME="$HOME" XDG_STATE_HOME="$XDG_STATE_HOME" TMUX=falso REGISTRO_COPIA="$REGISTRO_COPIA"
              REGISTRO_CLAUDE="$REGISTRO_CLAUDE" REGISTRO_GH="$REGISTRO_GH" REGISTRO_FILHOS="$REGISTRO_FILHOS")
    for v in $(compgen -e); do case "$v" in STUB_*) servidor+=("$v=${!v}") ;; esac; done
    [ -z "${STUB_SERVIDOR_GH:-}" ] || servidor+=(GH_TOKEN="$STUB_SERVIDOR_GH")
    exec env -i "${servidor[@]}" bash -c "${@: -1}" ;;
esac
exit 0"""
CLAUDE_FALSO = ('[ "${1:-}" = plugin ] && exit 0\n'
                'if [ -n "${GH_TOKEN+x}" ]; then h="$(printf %s "$GH_TOKEN" | sha256sum | cut -d" " -f1)"; else h=ausente; fi\n'
                'echo "$h" >> "$REGISTRO_CLAUDE"')
# `gh auth token` imprime a sentinela só sem GH_TOKEN no ambiente (o gh real dá precedência ao do ambiente); STUB_GH_SAIDA muda a saída
GH_FALSO = """echo "gh $1 $2|GH_TOKEN=${GH_TOKEN:+presente}" >> "$REGISTRO_GH"
case "$1" in
  auth) [ -z "${GH_TOKEN:-}" ] || { printf '%s\\n' "velho"; exit 0; }
        [ -z "${STUB_GH_FALHA:-}" ] || { echo "falhou $STUB_TOKEN" >&2; exit 1; }
        [ -z "${STUB_GH_SAIDA_E_FALHA:-}" ] || { echo "$STUB_TOKEN"; exit 1; }
        printf '%b' "${STUB_GH_SAIDA-$STUB_TOKEN\\n}" ;;
  api) case "$2" in
         user) printf '%b\\n' "${STUB_LOGIN:-conta-dono}" ;;
         *) echo "gh api $2" >> "$REGISTRO_GH"; [ -z "${STUB_ADMIN_FALHA:-}" ] || exit 1; echo "${STUB_ADMIN:-false}" ;;
       esac ;;
esac
exit 0"""
FILHO_FALSO = 'echo "$(basename "$0")|GH_TOKEN=${GH_TOKEN+presente}" >> "$REGISTRO_FILHOS"\nexit 0'


class GhTokenNoTmux(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = tmp = Path(self._tmp.name)
        self.home = tmp / "home"
        (self.home / "Forge" / "bin").mkdir(parents=True)
        vigente = self.home / ".local/share/forge/vigente"
        (vigente / ".git").mkdir(parents=True)
        (vigente / "bin").mkdir()
        # o script roda de uma árvore de plugin sem .git, para o forge-sempre-atual falso rodar de verdade
        plugin = tmp / "plugin"
        (plugin / "scripts").mkdir(parents=True)
        (plugin / "bin").mkdir()
        shutil.copy(RAIZ / "scripts" / "jarvis-forge", plugin / "scripts" / "jarvis-forge")
        self.script = plugin / "scripts" / "jarvis-forge"
        for caminho, corpo in ((vigente / "bin/forge-copia", COPIA_FALSA), (vigente / "bin/forge-check", FILHO_FALSO),
                               (self.home / "Forge/bin/forge-check", FILHO_FALSO), (plugin / "bin/forge-sempre-atual", FILHO_FALSO)):
            caminho.write_text(corpo if corpo is COPIA_FALSA else f"#!/usr/bin/env bash\n{corpo}\n", encoding="utf-8")
            caminho.chmod(0o755)
        bin_falso = tmp / "bin"
        bin_falso.mkdir()
        for nome, corpo in (("git", GIT_SEM_ORIGEM), ("claude", CLAUDE_FALSO), ("tmux", TMUX_FALSO), ("gh", GH_FALSO), ("sleep", SLEEP_FALSO)):
            (bin_falso / nome).write_text(f"#!/usr/bin/env bash\n{corpo}\n", encoding="utf-8")
            (bin_falso / nome).chmod(0o755)
        self.reg = {n: tmp / f"{n}.log" for n in ("tmux", "claude", "gh", "filhos", "copia")}
        env = {k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "STUB_", "XDG_", "GH_", "GITHUB_")) and k != "TMUX"}
        self.env = sem_git_herdado(
            env, HOME=str(self.home), PATH=f"{bin_falso}:{env['PATH']}", XDG_STATE_HOME=str(tmp / "estado"),
            REGISTRO_TMUX=str(self.reg["tmux"]), REGISTRO_CLAUDE=str(self.reg["claude"]), REGISTRO_GH=str(self.reg["gh"]),
            REGISTRO_FILHOS=str(self.reg["filhos"]), REGISTRO_COPIA=str(self.reg["copia"]), STUB_TOKEN=SENTINELA,
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def rodar(self, *args, **env):
        return subprocess.run(["bash", str(self.script), *args], env={**self.env, **env}, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=60, cwd=self.tmp)

    def ler(self, nome):
        return self.reg[nome].read_text().splitlines() if self.reg[nome].exists() else []

    def sentinela_em_arquivos(self):
        achou = []
        for d, _, nomes in os.walk(self.tmp):
            for n in nomes:
                c = Path(d) / n
                if c.is_file() and not c.is_symlink() and SENTINELA.encode() in c.read_bytes():
                    achou.append(str(c))
        return achou

    def confere_sem_vazar(self, r):
        self.assertNotIn(SENTINELA, r.stdout + r.stderr)
        self.assertEqual(self.sentinela_em_arquivos(), [])
        self.assertFalse([l for l in self.ler("tmux") if SENTINELA in l])

    # CA1, CA2, CA4, CA6
    def test_sessao_nova_so_o_claude_recebe_o_token_do_login_e_nao_o_do_servidor(self):
        r = self.rodar(STUB_SERVIDOR_GH="velho")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.ler("claude"), [HASH], "o claude recebe a sentinela, nem 'velho' nem ausente")
        self.confere_sem_vazar(r)
        tmux = "\n".join(self.ler("tmux"))
        for proibido in ("set-environment", "update-environment", " -e "):
            self.assertNotIn(proibido, f" {tmux} ")
        leituras = [l for l in self.ler("gh") if l.startswith("gh auth token")]
        self.assertEqual(leituras, ["gh auth token|GH_TOKEN="], "o gh leu o login sem GH_TOKEN no ambiente")
        filhos = self.ler("filhos")
        self.assertTrue(filhos, "o forge-check e o forge-sempre-atual falsos rodaram")
        self.assertTrue(all(f.endswith("GH_TOKEN=") for f in filhos), filhos)
        self.assertFalse([l for l in self.ler("copia") if "GH_TOKEN" in l])

    def test_filhos_da_primeira_passada_nao_herdam_o_token_do_terminal(self):
        r = self.rodar("--sem-tmux", GH_TOKEN="do-terminal", GITHUB_TOKEN="do-terminal")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.ler("filhos") and all(f.endswith("GH_TOKEN=") for f in self.ler("filhos")), self.ler("filhos"))
        self.assertEqual(self.ler("claude"), [HASH])

    # CA3, CA7
    def test_saida_ruim_do_gh_abre_sem_token_com_aviso_sem_o_valor(self):
        casos = {"rc1": {"STUB_GH_FALHA": "1"}, "vazia": {"STUB_GH_SAIDA": ""}, "duas linhas": {"STUB_GH_SAIDA": "a\\nb\\n"},
                 "esc": {"STUB_GH_SAIDA": "ab\\033c\\n"}, "espaco": {"STUB_GH_SAIDA": "ab cd\\n"},
                 "256": {"STUB_GH_SAIDA": "x" * 256 + "\\n"}}
        for nome, env in casos.items():
            with self.subTest(nome):
                for n in ("claude", "gh", "tmux"):
                    self.reg[n].unlink(missing_ok=True)
                r = self.rodar("--sem-tmux", **env)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.ler("claude"), ["ausente"])
                self.assertIn("não consegui ler um token válido do gh", r.stderr)
                self.assertNotIn("xxxxx", r.stderr)
                self.confere_sem_vazar(r)

    # CA5
    def test_admin_avisa_com_a_conta_e_nunca_barra(self):
        for nome, env, aviso in (("admin", {"STUB_ADMIN": "true"}, "a conta conta-dono tem Admin"),
                                 ("sem admin", {"STUB_ADMIN": "false"}, None),
                                 ("falha", {"STUB_ADMIN_FALHA": "1"}, "não conferi as permissões")):
            with self.subTest(nome):
                self.reg["claude"].unlink(missing_ok=True)
                r = self.rodar("--sem-tmux", **env)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.ler("claude"), [HASH], "a sessão abre nos três casos")
                if aviso:
                    self.assertIn(aviso, r.stderr)
                else:
                    self.assertNotIn("Admin", r.stderr)
                    self.assertNotIn("não conferi", r.stderr)
                self.confere_sem_vazar(r)

    # recomendado A1 do review: gh com saída no stdout e rc diferente de zero não vale como token
    def test_gh_com_saida_e_rc_diferente_de_zero_abre_sem_token(self):
        r = self.rodar("--sem-tmux", STUB_GH_SAIDA_E_FALHA="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.ler("claude"), ["ausente"])
        self.assertIn("não consegui ler um token válido do gh", r.stderr)
        self.confere_sem_vazar(r)

    # recomendado A2 do review: origin sem URL não chama o gh api com o token
    def test_origin_sem_url_nao_chama_o_gh_api_e_avisa(self):
        r = self.rodar("--sem-tmux", STUB_SEM_ORIGEM="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([l for l in self.ler("gh") if l.startswith("gh api")], [])
        self.assertIn("não conferi as permissões", r.stderr)
        self.assertEqual(self.ler("claude"), [HASH])
        self.confere_sem_vazar(r)

    # recomendado A1 da QA: o login com caractere de controle chega ao aviso só alfanumérico
    def test_login_com_escape_sai_saneado_no_aviso_de_admin(self):
        r = self.rodar("--sem-tmux", STUB_ADMIN="true", STUB_LOGIN="mal\\033[31mva\\007")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("a conta mal31mva tem Admin", r.stderr)
        self.assertNotIn("\033", r.stderr)
        self.assertNotIn("\007", r.stderr)

    # recomendado A1 da segurança: o descarte do GH_TOKEN herdado é avisado, sem o valor
    def test_gh_token_herdado_descartado_avisa_sem_o_valor(self):
        r = self.rodar("--sem-tmux", GH_TOKEN="VALOR-DO-TERMINAL-1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ignorei o GH_TOKEN do ambiente", r.stderr)
        self.assertNotIn("VALOR-DO-TERMINAL-1", r.stdout + r.stderr)
        self.assertEqual(self.ler("claude"), [HASH])
        limpo = self.rodar("--sem-tmux")
        self.assertNotIn("ignorei o GH_TOKEN", limpo.stderr)

    # S1 (review A4, segurança A1): no modo padrão (tmux) o aviso também sai, vindo do sinal levado no env da reentrada
    def test_gh_token_herdado_descartado_avisa_no_modo_padrao_com_tmux(self):
        r = self.rodar(GH_TOKEN="VALOR-DO-TERMINAL-1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ignorei o GH_TOKEN do ambiente", r.stderr)
        self.assertNotIn("VALOR-DO-TERMINAL-1", r.stdout + r.stderr)
        self.assertNotIn("VALOR-DO-TERMINAL-1", "\n".join(self.ler("tmux")))
        self.assertEqual(self.ler("claude"), [HASH])
        self.assertNotIn("ignorei o GH_TOKEN", self.rodar().stderr)
        self.assertNotIn("ignorei o GH_TOKEN", self.rodar(FORGE_TOKEN_HERDADO="1").stderr, "o sinal solto, sem reentrada, não vale")

    # recomendado A2 da segurança: pausa de 3 s depois de um aviso, só com terminal em stderr
    def test_aviso_de_admin_pausa_so_com_terminal(self):
        sem_tty = self.rodar("--sem-tmux", STUB_ADMIN="true")
        self.assertNotIn("sleep 3", self.ler("gh"))
        self.reg["gh"].unlink(missing_ok=True)
        mestre, escravo = pty.openpty()
        try:
            r = subprocess.run(["bash", str(self.script), "--sem-tmux"], env={**self.env, "STUB_ADMIN": "true"},
                               stdout=subprocess.DEVNULL, stderr=escravo, stdin=subprocess.DEVNULL, timeout=60, cwd=self.tmp)
        finally:
            os.close(escravo)
            os.close(mestre)
        self.assertEqual((sem_tty.returncode, r.returncode), (0, 0))
        self.assertIn("sleep 3", self.ler("gh"))

    # CA8
    def test_reanexar_a_sessao_aberta_nao_le_o_token(self):
        r = self.rodar(STUB_SESSAO_ABERTA="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([l for l in self.ler("gh") if l.startswith("gh auth")], [])
        self.assertEqual(self.ler("claude"), [])

    # CA9
    def test_dev_e_sem_tmux_leem_no_proprio_processo_sem_argv(self):
        for args in (("--sem-tmux",), ("--dev", "--sem-tmux"), ("--dev",)):
            with self.subTest(args):
                for n in ("claude", "tmux", "filhos"):
                    self.reg[n].unlink(missing_ok=True)
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.ler("claude"), [HASH])
                self.confere_sem_vazar(r)
                self.assertTrue(all(f.endswith("GH_TOKEN=") for f in self.ler("filhos")))

    def test_estatico_script_nao_mexe_no_ambiente_nem_no_acesso_do_tmux(self):
        texto = (RAIZ / "scripts" / "jarvis-forge").read_text(encoding="utf-8")
        for proibido in ("set-environment", "update-environment", "server-access", "export GH_TOKEN=\"$gh", "set -x"):
            self.assertNotIn(proibido, texto)


if __name__ == "__main__":
    unittest.main()
