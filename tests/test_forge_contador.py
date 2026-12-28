"""bin/forge-contador: linha da versão (fragmentos da develop, patch acima, teto) e visão do backlog."""
import base64
import http.server
import json
import os
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-contador"

QUADRO = """# Quadro

## Entrada
| ID | Cartão | Obs. |
|---|---|---|
| A | a | x |
| B | b | x |

## Pronto para fazer (WIP 5)
| ID | Cartão | Obs. |
|---|---|---|
| C | c | x |

## Code review (WIP 2)
| ID | Cartão | Obs. |
|---|---|---|

## Pronto
| ID | Cartão | Obs. |
|---|---|---|
| D | d | x |

## Fechado sem entrega
| ID | Cartão | Obs. |
|---|---|---|
| E | e | x |

## Aguardando o dono (PA-6: ação · comando)
| ID | Cartão | Obs. |
|---|---|---|
| F | f | x |
"""


def historico(*linhas):
    return "- 2026-11-22 nota solta fora da tabela\n| Quando | Cartão | De | Para | Obs. |\n|---|---|---|---|---|\n" + "".join(
        f"| {q} | X | {de} | {para} | o |\n" for q, de, para in linhas)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name).resolve()
        self.raiz = self.dir / "repo"
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON"))}
                                  | {"HOME": str(self.dir), "GIT_CONFIG_GLOBAL": "/dev/null",
                                     "GIT_CONFIG_SYSTEM": "/dev/null"})
        self.git("init", "-q", "-b", "develop", str(self.raiz), cwd=self.dir)

    def git(self, *a, cwd=None):
        return subprocess.run(["git", *a], cwd=cwd or self.raiz, env=self.env, capture_output=True, text=True,
                              check=True)

    def commit(self, arquivos, msg="c"):
        for nome, texto in arquivos.items():
            p = self.raiz / nome
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(texto, encoding="utf-8")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", msg)

    def contador(self, *a):
        return subprocess.run([sys.executable, "-I", str(BIN), "--raiz", str(self.raiz), *a], cwd=self.dir,
                              env=self.env, capture_output=True, text=True)

    def escrever(self, nome, texto):
        p = self.dir / nome
        p.write_text(texto, encoding="utf-8")
        return str(p)


class LinhaDaVersao(Base):
    def test_conta_fragmentos_sem_readme_e_sobe_o_patch(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "1.4.9"}),
                     "changelog.d/README.md": "r", "changelog.d/a.md": "a", "changelog.d/b.md": "b",
                     "changelog.d/nota.txt": "n"})
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (0, "1.5.0: 2 de 20 (develop local, sem origin)\n"), r.stderr)

    def test_versao_corta_no_9(self):
        # VERSAO-PATCH-ATE-9 (v048 E2.1): depois de X.Y.9 vem X.(Y+1).0; o patch nunca passa de 9
        for atual, seguinte in (("0.47.9", "0.48.0"), ("0.47.19", "0.48.0"), ("0.48.0", "0.48.1"),
                                ("0.48.8", "0.48.9"), ("0.48.9", "0.49.0")):
            with self.subTest(atual=atual):
                self.commit({".claude-plugin/plugin.json": json.dumps({"version": atual}), "changelog.d/a.md": "a"})
                r = self.contador()
                self.assertEqual((r.returncode, r.stdout), (0, f"{seguinte}: 1 de 20 (develop local, sem origin)\n"), r.stderr)

    def test_readme_com_caixa_mista_nao_conta(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "1.4.9"}),
                     "changelog.d/Readme.md": "r", "changelog.d/a.md": "a"})
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (0, "1.5.0: 1 de 20 (develop local, sem origin)\n"), r.stderr)

    def test_le_a_ref_e_nao_a_arvore(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}), "changelog.d/a.md": "a"})
        (self.raiz / "changelog.d" / "solto.md").write_text("s", encoding="utf-8")
        self.assertEqual(self.contador().stdout, "0.1.1: 1 de 20 (develop local, sem origin)\n")

    def test_sem_plugin_json_usa_a_ultima_marca(self):
        self.commit({"changelog.d/a.md": "a"})
        self.git("tag", "v2.0.3")
        self.assertEqual(self.contador().stdout, "2.0.4: 1 de 20 (develop local, sem origin)\n")

    def test_sem_plugin_json_nem_marca_parte_de_zero(self):
        self.commit({"changelog.d/a.md": "a"})
        self.assertEqual(self.contador().stdout, "0.0.1: 1 de 20 (develop local, sem origin)\n")

    def test_teto_da_configuracao(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}),
                     ".forge/config.json": json.dumps({"teto_versao": 7}), "changelog.d/README.md": "r"})
        self.assertEqual(self.contador().stdout, "0.1.1: 0 de 7 (develop local, sem origin)\n")

    def test_fragmento_com_nome_nao_ascii_conta(self):
        self.commit({"changelog.d/a.md": "a", "changelog.d/ação.md": "b", "changelog.d/çé.md": "c"})
        self.assertEqual(self.contador().stdout, "0.0.1: 3 de 20 (develop local, sem origin)\n")

    def test_plugin_json_ilegivel_e_erro(self):
        for texto in ("{", "[]"):
            with self.subTest(texto=texto):
                self.commit({".claude-plugin/plugin.json": texto})
                r = self.contador()
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertIn("versão ilegível", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_teto_invalido_e_erro(self):
        for valor in (0, "20", True, -3):
            with self.subTest(valor=valor):
                self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}),
                             ".forge/config.json": json.dumps({"teto_versao": valor})})
                r = self.contador()
                self.assertEqual(r.returncode, 2)
                self.assertIn("teto_versao", r.stderr)

    def test_versao_ilegivel_e_erro(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "1.2"})})
        r = self.contador()
        self.assertEqual(r.returncode, 2)
        self.assertIn("versão ilegível", r.stderr)

    def test_configuracao_ilegivel_e_erro(self):
        for texto in ("{", "[]"):
            with self.subTest(texto=texto):
                self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}),
                             ".forge/config.json": texto})
                r = self.contador()
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertIn("config.json", r.stderr)

    def test_ref_inexistente_e_erro(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"})})
        r = self.contador("--ref", "nao-existe")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("git ", r.stderr)

    def test_com_ref_nao_diz_a_fonte(self):
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}), "changelog.d/a.md": "a"})
        self.assertEqual(self.contador("--ref", "develop").stdout, "0.1.1: 1 de 20\n")

    def test_sem_develop_e_erro(self):
        self.commit({"x": "x"})
        self.git("branch", "-m", "outra")
        r = self.contador()
        self.assertEqual(r.returncode, 2)
        self.assertIn("--ref", r.stderr)


class SemChangelog(Base):
    """Projeto sem changelog.d/: N = PRs mesclados (merge ou squash #n) na ref desde a última marca."""

    def test_conta_merges_e_squashes_desde_a_marca(self):
        self.commit({"a": "a"}, "feat: antes da marca (#1)")
        self.git("tag", "v1.2.0")
        self.commit({"b": "b"}, "feat: item (#2)")
        self.commit({"c": "c"}, "chore: direto, sem PR")
        self.git("switch", "-q", "-c", "ramo")
        self.commit({"d": "d"}, "wip interno (#90)")
        self.git("switch", "-q", "develop")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m",
                 "Merge pull request #3 from x/ramo", "ramo")
        self.commit({"e": "e"}, "fix: outro item (#4)")
        self.assertEqual(self.contador().stdout, "1.2.1: 3 de 20 (develop local, sem origin)\n")

    def test_sem_pr_reconhecivel_diz_sem_contagem(self):
        self.commit({"a": "a"})
        self.git("tag", "v1.2.0")
        self.commit({"b": "b"}, "chore: direto, sem PR")
        self.assertEqual(self.contador().stdout, "1.2.1: sem contagem de 20 (develop local, sem origin)\n")

    def test_marca_no_topo_da_zero(self):
        self.commit({"a": "a"}, "chore: direto")
        self.git("tag", "v1.2.0")
        self.assertEqual(self.contador().stdout, "1.2.1: 0 de 20 (develop local, sem origin)\n")


class ComOrigin(Base):
    """Cópia com um origin local que já recebeu dois itens a mais."""

    def setUp(self):
        super().setUp()
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}), "changelog.d/a.md": "a"})
        self.remoto = self.dir / "remoto.git"
        self.git("clone", "-q", "--bare", str(self.raiz), str(self.remoto), cwd=self.dir)
        remoto_sem_manutencao(self.remoto)
        self.git("remote", "add", "origin", str(self.remoto))
        self.git("fetch", "-q", "origin")
        self.velha = self.git("rev-parse", "origin/develop").stdout.strip()
        outra = self.dir / "outra"  # outra cópia integra dois itens; esta fica com a origin/develop atrasada
        self.git("clone", "-q", str(self.remoto), str(outra), cwd=self.dir)
        for nome in ("b", "c"):
            (outra / "changelog.d" / f"{nome}.md").write_text(nome, encoding="utf-8")
            self.git("add", "-A", cwd=outra)
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome, cwd=outra)
        self.git("push", "-q", "origin", "develop", cwd=outra)
        self.nova = self.git("rev-parse", "HEAD", cwd=outra).stdout.strip()


class DevelopDoOrigin(ComOrigin):
    """DEVELOP-DO-GITHUB (v048 E14.1): sem --ref, conta pela develop do origin agora, nunca pela origin/develop local velha."""

    def test_origin_develop_atrasada_conta_pela_do_origin(self):
        self.assertEqual(self.contador("--ref", "origin/develop").stdout, "0.1.1: 1 de 20\n")  # o número velho
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (0, f"0.1.1: 3 de 20 (develop do origin em {self.nova[:12]})\n"),
                         r.stderr)

    def test_commit_ja_presente_conta_sem_fetch(self):
        self.git("fetch", "-q", "origin")
        self.git("update-ref", "refs/remotes/origin/develop", self.velha)  # o commit fica, a ref local volta
        r = self.contador()
        self.assertEqual(r.stdout, f"0.1.1: 3 de 20 (develop do origin em {self.nova[:12]})\n", r.stderr)
        self.assertEqual(self.git("rev-parse", "origin/develop").stdout.strip(), self.velha)

    def test_origin_ilegivel_e_erro_claro(self):
        self.git("remote", "set-url", "origin", str(self.dir / "nao-existe.git"))
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("não li a develop do origin", r.stderr)
        self.assertIn("--ref", r.stderr)

    def test_origin_sem_develop_e_erro_claro(self):
        self.git("--git-dir", str(self.remoto), "branch", "-m", "develop", "outra")
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("não li a develop do origin", r.stderr)

    def test_fetch_que_falha_e_erro_claro(self):
        # packObjectsHook só vale da configuração global: o ls-remote passa, o fetch (que empacota) falha
        cfg = self.dir / "gitconfig"
        cfg.write_text("[uploadpack]\n\tpackObjectsHook = false\n", encoding="utf-8")
        self.env["GIT_CONFIG_GLOBAL"] = str(cfg)
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn(f"a develop do origin está em {self.nova[:12]}, que falta aqui, e o fetch falhou", r.stderr)

    def isca(self):
        """Ramo órfão `a/refs/heads/develop` no origin (plugin.json 5.0.8): o ls-remote o lista antes da develop real."""
        self.git("switch", "-q", "--orphan", "isca")
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "5.0.8"})}, "isca")
        self.git("push", "-q", "origin", "isca:refs/heads/a/refs/heads/develop")
        self.git("switch", "-q", "develop")

    def test_ramo_que_termina_em_refs_heads_develop_nao_e_a_develop(self):
        # sonda S1 da revisao-seguranca (731bb09): conta pela develop real, não pela isca
        self.isca()
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (0, f"0.1.1: 3 de 20 (develop do origin em {self.nova[:12]})\n"),
                         r.stderr)

    def test_so_a_isca_sem_a_develop_e_erro_claro(self):
        # sonda S2 da revisao-seguranca (731bb09): sem a develop real, rc=2 com o motivo e sem número
        self.isca()
        self.git("--git-dir", str(self.remoto), "branch", "-m", "develop", "outra")
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("não li a develop do origin", r.stderr)
        self.assertIn("o origin não tem refs/heads/develop", r.stderr)

    def test_sem_origin_nem_develop_e_erro(self):
        self.git("remote", "remove", "origin")
        self.git("branch", "-m", "outra")
        r = self.contador()
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("sem origin e sem develop", r.stderr)


SERVE_UPLOAD = 'exec git-upload-pack "$@"\n'
SERVE_SSH = 'for u; do :; done\nexec sh -c "$u"\n'  # faz o papel do ssh: roda aqui o comando pedido


class ConfigDaCopia(ComOrigin):
    """GIT-LIDO-CONFIG-DA-COPIA (v049 E1.4175): a config local da cópia não roda programa nem recebe credencial; a do usuário
    segue valendo. O programa de teste só grava um marcador."""

    def setUp(self):
        super().setUp()
        self.marca = self.dir / "marcador"
        self.usuario = self.dir / "config-do-usuario"
        self.usuario.write_text("", encoding="utf-8")
        self.env.pop("SSH_ASKPASS", None)
        self.env |= {"GIT_CONFIG_GLOBAL": str(self.usuario), "no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"}
        self.contou = f"0.1.1: 3 de 20 (develop do origin em {self.nova[:12]})\n"

    def programa(self, nome, corpo="", marca=True):
        p = self.dir / nome
        p.parent.mkdir(exist_ok=True)
        p.write_text("#!/bin/sh\n" + (f'echo {p.name} >> "{self.marca}"\n' if marca else "") + corpo, encoding="utf-8")
        p.chmod(0o755)
        return str(p)

    def copia(self, chave, valor):
        self.git("config", chave, valor)

    def do_usuario(self, chave, valor):
        self.git("config", "--global", "--add", chave, valor)

    def rodaram(self):
        return set(self.marca.read_text(encoding="utf-8").split()) if self.marca.exists() else set()

    def confere(self, r, rodou=()):
        """A contagem certa, e só os programas de `rodou` no marcador."""
        self.assertEqual((r.returncode, r.stdout), (0, self.contou), r.stderr)
        self.assertEqual(self.rodaram(), set(rodou))

    def recusa(self, r, texto):
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn(texto, r.stderr)
        self.assertEqual(self.rodaram(), set())

    def pelo_ssh(self):
        self.git("remote", "set-url", "origin", f"ssh://descartavel.invalid{self.remoto}")
        self.programa("bin/ssh", SERVE_SSH)
        self.env["PATH"] = f"{self.dir / 'bin'}{os.pathsep}{self.env['PATH']}"

    def pelo_https(self):
        """origin https em 127.0.0.1 que pede senha, com o certificado aceito pela config do usuário."""
        cert, chave, pasta = self.dir / "cert.pem", self.dir / "chave.pem", str(self.dir)
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=127.0.0.1",
                        "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", str(chave), "-out", str(cert)],
                       check=True, capture_output=True)
        self.git("--git-dir", str(self.remoto), "update-server-info")
        certo = "Basic " + base64.b64encode(b"u:p").decode()

        class Servidor(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **k):
                super().__init__(*a, directory=pasta, **k)

            def do_GET(self):
                if self.headers.get("Authorization") == certo:
                    return super().do_GET()
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="x"')
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *a):
                pass

        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
        contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        contexto.load_cert_chain(cert, chave)
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.git("remote", "set-url", "origin", f"https://127.0.0.1:{servidor.server_address[1]}/remoto.git")
        self.do_usuario("http.sslCAInfo", str(cert))

    def credencial_do_usuario(self):
        self.do_usuario("credential.helper", self.programa(
            "ajudante-do-usuario", '[ "$1" = get ] || exit 0\necho username=u; echo password=p; exit 0\n', marca=False))

    def parcial(self):
        """Troca a cópia por uma parcial (sem os arquivos) do origin."""
        self.git("--git-dir", str(self.remoto), "config", "uploadpack.allowFilter", "true")
        self.raiz = self.dir / "parcial"
        self.git("clone", "-q", "--filter=blob:none", "--no-checkout", f"file://{self.remoto}", str(self.raiz), cwd=self.dir)

    def test_t1_uploadpack_da_copia_nao_roda(self):
        self.copia("remote.origin.uploadpack", self.programa("up", SERVE_UPLOAD))
        self.confere(self.contador())  # o commit falta: ls-remote e fetch
        self.confere(self.contador())  # o commit já veio: só o ls-remote

    def test_t2_busca_do_commit_que_falta_nao_roda(self):
        self.copia("remote.origin.promisor", "true")
        self.copia("remote.origin.uploadpack", self.programa("up", SERVE_UPLOAD))
        self.confere(self.contador())

    def test_t3_ssh_da_copia_nao_roda(self):
        self.pelo_ssh()
        self.copia("core.sshCommand", self.programa("ssh-da-copia", SERVE_SSH))
        self.confere(self.contador(), {"ssh"})

    def test_t4_desvio_para_programa_nao_roda(self):
        self.copia("protocol.ext.allow", "always")
        self.copia(f"url.ext::{self.programa('ext')}.insteadOf", str(self.remoto))
        self.recusa(self.contador(), "não li a develop do origin; conte por uma ref local com --ref")

    def test_t5_credencial_da_copia_nao_roda_nem_recebe_a_senha(self):
        self.pelo_https()
        self.copia("credential.helper", self.programa("ajudante-da-copia"))
        r = self.contador()
        self.recusa(r, "não li a develop do origin")
        self.assertIn("sem usar o que a config desta cópia define (credential.helper)", r.stderr)
        self.credencial_do_usuario()
        self.confere(self.contador())

    def test_t6_askpass_da_copia_nao_roda(self):
        self.pelo_https()
        self.copia("core.askPass", self.programa("askpass"))
        self.recusa(self.contador(), "não li a develop do origin")

    def test_t7_gancho_da_copia_nao_roda(self):
        self.programa("ganchos/reference-transaction", "cat > /dev/null\n")
        self.copia("core.hooksPath", str(self.dir / "ganchos"))
        self.confere(self.contador())

    def test_busca_da_copia_parcial_nao_roda_a_manutencao_da_copia(self):
        self.parcial()
        self.env = {k: v for k, v in self.env.items() if k == "GIT_CONFIG_GLOBAL" or not k.startswith("GIT_CONFIG_")}
        self.env["GIT_CONFIG_NOSYSTEM"] = "1"
        for chave, valor in (("gc.auto", "1"), ("gc.autoPackLimit", "1"), ("gc.autoDetach", "false"),
                             ("maintenance.autoDetach", "false"), ("gc.pruneExpire", "now"),
                             ("gc.recentObjectsHook", self.programa("manutencao"))):
            self.copia(chave, valor)
        solto = self.dir / "solto"
        for i in range(600):  # o git estima os objetos soltos por uma pasta só (objects/17)
            solto.write_text(str(i), encoding="utf-8")
            if self.git("hash-object", "-w", str(solto)).stdout.startswith("17") and i > 300:
                break
        r = self.contador("--ref", "origin/develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 3 de 20\n"), r.stderr)
        self.assertEqual(self.rodaram(), set())

    def test_leitura_do_log_nao_roda_o_gpg_da_copia(self):
        self.copia("log.showSignature", "true")
        self.copia("gpg.program", self.programa("gpg"))
        cru = self.git("cat-file", "commit", "develop").stdout.replace(
            "\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----\n\n", 1)
        sha = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=self.raiz, env=self.env, input=cru,
                             capture_output=True, text=True, check=True).stdout.strip()
        r = self.contador("--por-dia", "--ref", sha)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rodaram(), set())

    def test_l1_ssh_da_config_do_usuario_roda(self):
        self.pelo_ssh()
        self.do_usuario("core.sshCommand", self.programa("ssh-do-usuario", SERVE_SSH))
        self.confere(self.contador(), {"ssh-do-usuario"})

    def test_l2_https_com_a_credencial_e_o_certificado_do_usuario(self):
        self.pelo_https()
        self.credencial_do_usuario()
        self.confere(self.contador())

    def test_l3_apelido_de_url_do_usuario(self):
        self.git("remote", "set-url", "origin", "apelido:remoto.git")
        self.do_usuario(f"url.{self.dir}/.insteadOf", "apelido:")
        self.confere(self.contador())

    def test_l4_copia_parcial_le_a_versao_do_plugin_json(self):
        self.parcial()
        r = self.contador("--ref", "origin/develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 3 de 20\n"), r.stderr)
        self.confere(self.contador())

    def test_copia_parcial_nao_busca_pelo_programa_da_copia(self):
        self.parcial()
        self.copia("remote.origin.uploadpack", self.programa("up", SERVE_UPLOAD))
        for args in ((), ("--ref", "origin/develop")):
            with self.subTest(args=args):
                r = self.contador(*args)
                self.recusa(r, "não se lê nesta cópia; se ela é parcial, tire o remote.<nome>.uploadpack")
                self.assertNotIn("sem usar o que a config desta cópia define", r.stderr)  # o aviso é só do comando de rede

    def test_conferir_se_o_commit_existe_nao_busca_na_rede(self):
        self.git("--git-dir", str(self.remoto), "branch", "-f", "develop", self.velha)
        self.parcial()  # clonada antes dos dois itens: o commit da develop de agora falta nela
        self.git("--git-dir", str(self.remoto), "branch", "-f", "develop", self.nova)
        self.env["GIT_TRACE"] = str(self.dir / "rastro")
        self.confere(self.contador())
        rastro = (self.dir / "rastro").read_text(encoding="utf-8", errors="replace").splitlines()
        buscas = [x for x in rastro if "run_command" in x and "negotiationAlgorithm=noop" in x]
        self.assertEqual(len(buscas), 1, buscas)  # só a do plugin.json; a do commit é o fetch protegido

    def test_copia_parcial_busca_pelo_ssh_do_usuario(self):
        self.parcial()
        self.pelo_ssh()
        self.copia("core.sshCommand", self.programa("ssh-da-copia", SERVE_SSH))
        r = self.contador("--ref", "origin/develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 3 de 20\n"), r.stderr)
        self.assertEqual(self.rodaram(), {"ssh"})

    def test_restricao_do_ambiente_de_quem_chama_segue_valendo(self):
        self.parcial()
        for nome, valor, args in (("GIT_ALLOW_PROTOCOL", "https", ()),
                                  ("GIT_NO_LAZY_FETCH", "1", ("--ref", "origin/develop"))):
            with self.subTest(nome):
                self.env[nome] = valor
                self.assertEqual(self.contador(*args).returncode, 2)
                del self.env[nome]

    def test_config_ilegivel_e_erro_claro(self):
        with (self.raiz / ".git" / "config").open("a", encoding="utf-8") as f:
            f.write("[quebrada\n")
        self.recusa(self.contador(), "não li a config do git em")


class RefAtrasada(Base):
    """CONTADOR-REF-ATRASADA-SILENCIO (v049 E1.348): com --ref, o stderr diz a ref e o sha contados e avisa se a ref
    local está atrás da origin/develop que o repositório já conhece; o stdout segue o mesmo (o V4 do forge-fechar o lê)."""

    def setUp(self):
        super().setUp()
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}), "changelog.d/a.md": "a"})
        self.velha = self.git("rev-parse", "HEAD").stdout.strip()
        outra = self.dir / "outra"  # outra cópia integra dois itens; o fetch traz a origin/develop, a develop fica
        self.git("clone", "-q", str(self.raiz), str(outra), cwd=self.dir)
        for nome in ("b", "c"):
            (outra / "changelog.d" / f"{nome}.md").write_text(nome, encoding="utf-8")
            self.git("add", "-A", cwd=outra)
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome, cwd=outra)
        self.nova = self.git("rev-parse", "HEAD", cwd=outra).stdout.strip()
        self.git("remote", "add", "origin", str(outra))
        self.git("fetch", "-q", "origin")

    def test_ref_local_atrasada_avisa_com_a_ref_e_o_sha(self):
        # sonda do ataque (E1.348): antes, 1 de 20 com rc=0 e o stderr vazio
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 1 de 20\n"), r.stderr)
        self.assertEqual(r.stderr, f"forge-contador: contou --ref develop em {self.velha[:12]}\n"
                         f"forge-contador: aviso: develop está 2 commit(s) atrás de refs/remotes/origin/develop "
                         f"({self.nova[:12]}), que o repositório já conhece; a contagem pode sair menor: atualize a "
                         f"ref ou conte sem --ref (a develop do origin agora)\n")

    def test_um_commit_atras_ja_avisa(self):
        self.git("update-ref", "refs/heads/develop", self.git("rev-parse", "origin/develop~1").stdout.strip())
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 2 de 20\n"), r.stderr)
        self.assertIn("aviso: develop está 1 commit(s) atrás de refs/remotes/origin/develop", r.stderr)

    def test_ref_em_dia_so_diz_a_ref_e_o_sha(self):
        self.git("update-ref", "refs/heads/develop", self.nova)
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "0.1.1: 3 de 20\n"), r.stderr)
        self.assertEqual(r.stderr, f"forge-contador: contou --ref develop em {self.nova[:12]}\n")

    def test_ref_remota_e_por_dia_dizem_a_ref_sem_aviso_na_remota(self):
        r = self.contador("--ref", "origin/develop")
        self.assertEqual((r.returncode, r.stdout, r.stderr),
                         (0, "0.1.1: 3 de 20\n", f"forge-contador: contou --ref origin/develop em {self.nova[:12]}\n"))
        r = self.contador("--por-dia", "--ref", "develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("aviso: develop está 2 commit(s) atrás", r.stderr)

    def test_sem_origin_diz_a_ref_sem_aviso(self):
        self.git("remote", "remove", "origin")
        r = self.contador("--ref", "develop")
        self.assertEqual((r.returncode, r.stdout, r.stderr),
                         (0, "0.1.1: 1 de 20\n", f"forge-contador: contou --ref develop em {self.velha[:12]}\n"))

    def test_ref_inexistente_e_erro_com_o_motivo_do_git(self):
        r = self.contador("--ref", "nao-existe")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("nao-existe", r.stderr)
        self.assertNotIn("contou", r.stderr)


class Backlog(Base):
    def setUp(self):
        super().setUp()
        self.commit({".claude-plugin/plugin.json": json.dumps({"version": "0.1.0"}),
                     ".forge/config.json": json.dumps({"teto_versao": 3})})
        self.quadro = self.escrever("KANBAN.md", QUADRO)

    def test_so_quadro(self):
        r = self.contador("--quadro", self.quadro)
        self.assertEqual(r.stdout.splitlines()[1],
                         "backlog: 4 abertos (Entrada 2 · Pronto para fazer 1 · Aguardando o dono 1)"
                         " · versões que faltam: 2")
        self.assertEqual(len(r.stdout.splitlines()), 2)

    def test_previsao_pela_vazao_liquida(self):
        h = self.escrever("h.md", historico(
            ("2026-11-20T10:00-03:00", "Entrada", "Pronto"),
            ("2026-11-21T10:00-03:00", "Pronto para fazer", "Fechado sem entrega"),
            ("2026-11-22T09:00-03:00", "—", "Entrada"),
            ("2026-11-22T10:00-03:00", "Code review", "Pronto"),
            ("2026-11-22T11:00-03:00", "Code review", "Pronto"),
            ("2026-11-22T12:00-03:00", "Entrada", "Pronto para fazer"),
            ("2026-11-22T13:00-03:00", "Pronto", "Fechado sem entrega"),
            ("sem data", "—", "Entrada"),
            ("2026-11-19T10:00-03:00", "Entrada", "Pronto")))
        linhas = self.contador("--quadro", self.quadro, "--historico", h, "--data", "2026-11-22").stdout.splitlines()
        self.assertTrue(linhas[1].endswith(" · hoje +1 -2"), linhas[1])
        self.assertEqual(linhas[2], "previsão: 2026-11-26 pela vazão líquida de 1.0/dia nos últimos 3 dias")

    def test_crescendo_sem_data(self):
        h = self.escrever("h.md", historico(
            ("2026-11-22T09:00-03:00", "—", "Entrada"),
            ("2026-11-22T09:10-03:00", "Pronto", "Entrada"),
            ("2026-11-21T09:00-03:00", "Entrada", "Pronto")))
        linhas = self.contador("--quadro", self.quadro, "--historico", h, "--data", "2026-11-22").stdout.splitlines()
        self.assertTrue(linhas[1].endswith(" · hoje +2 -0 (crescendo)"), linhas[1])
        self.assertEqual(linhas[2], "previsão: sem data enquanto crescer")

    def test_quadro_vazio(self):
        vazio = self.escrever("vazio.md", "## Entrada\n| ID | Cartão |\n|---|---|\n\n## Pronto\n| ID | Cartão |\n|---|---|\n| D | d |\n")
        self.assertEqual(self.contador("--quadro", vazio).stdout.splitlines()[1],
                         "backlog: 0 abertos (nenhum) · versões que faltam: 0")

    def test_vazao_zero_sem_data(self):
        h = self.escrever("h.md", historico(
            ("2026-11-22T09:00-03:00", "—", "Entrada"),
            ("2026-11-22T10:00-03:00", "Entrada", "Pronto")))
        linhas = self.contador("--quadro", self.quadro, "--historico", h, "--data", "2026-11-22").stdout.splitlines()
        self.assertTrue(linhas[1].endswith(" · hoje +1 -1"), linhas[1])
        self.assertEqual(linhas[2], "previsão: sem data enquanto crescer")

    def test_historico_sem_quadro_e_recusado(self):
        r = self.contador("--historico", self.escrever("h.md", historico()))
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("--historico pede --quadro", r.stderr)

    def test_previsao_alem_do_calendario_e_erro(self):
        h = self.escrever("h.md", historico(("9999-12-31T10:00-03:00", "Entrada", "Pronto")))
        r = self.contador("--quadro", self.quadro, "--historico", h, "--data", "9999-12-31")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertTrue(r.stderr.startswith("forge-contador: "), r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_quadro_fora_de_utf8_e_erro(self):
        quadro = self.dir / "ruim.md"
        quadro.write_bytes(b"## Entrada\n| A | \xff |\n")
        r = self.contador("--quadro", str(quadro))
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("não é UTF-8", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_quadro_ausente_e_erro(self):
        r = self.contador("--quadro", str(self.dir / "nao.md"))
        self.assertEqual((r.returncode, r.stdout), (2, ""))


class RitmoPorDia(Base):
    """M2-REGISTRO-RITMO-DIA (v048 E14.250): --por-dia conta os itens que entraram na develop em cada dia, com os PRs."""

    def setUp(self):
        super().setUp()
        self.env["TZ"] = "UTC"

    def em(self, quando, msg):
        self.env["GIT_COMMITTER_DATE"] = quando
        self.commit({msg: msg}, msg)
        del self.env["GIT_COMMITTER_DATE"]

    def tres_merges(self):
        self.em("2026-11-27T10:00:00+00:00", "feat: a (#1)")
        self.em("2026-11-27T15:00:00+00:00", "Merge pull request #2 from x/b")
        self.em("2026-11-28T09:00:00+00:00", "fix: c (#3)")

    def test_dois_dias_dao_duas_linhas_com_os_prs(self):
        self.tres_merges()
        r = self.contador("--por-dia", "--data", "2026-11-29")
        self.assertEqual((r.returncode, r.stdout), (0, "dia: 2026-11-27 itens=2 prs=#1,#2\ndia: 2026-11-28 itens=1 prs=#3\n"
                                                      "ritmo: 2 dias, mediana 1.5 itens/dia (develop local, sem origin)\n"),
                         r.stderr)

    def test_merge_sem_numero_sai_em_fora_e_nao_conta(self):
        self.em("2026-11-27T10:00:00+00:00", "feat: a (#1)")
        self.em("2026-11-27T11:00:00+00:00", "chore: direto")
        sha = self.git("rev-parse", "--short=7", "HEAD").stdout.strip()
        r = self.contador("--por-dia", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout),
                         (0, f"dia: 2026-11-27 itens=1 prs=#1\nfora: {sha} chore: direto\nritmo: 1 dias, mediana 1 itens/dia\n"),
                         r.stderr)

    def test_dia_pelo_fuso_da_maquina(self):
        self.em("2026-11-27T23:30:00-03:00", "feat: a (#1)")
        r = self.contador("--por-dia", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (0, "dia: 2026-11-28 itens=1 prs=#1\nritmo: 1 dias, mediana 1 itens/dia\n"),
                         r.stderr)

    def test_ref_que_comeca_com_traco_e_recusada(self):
        # sonda S1 da segurança: forge-contador --raiz . --ref=--output=/tmp/claude-0/sonda-sec/injetado --por-dia --desde 2020-01-01
        self.tres_merges()
        alvo = self.dir / "injetado"
        r = self.contador("--ref=--output=" + str(alvo), "--por-dia", "--desde", "2020-01-01", "--data", "2026-11-29")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("começa com '-'", r.stderr)
        self.assertFalse(alvo.exists())

    def test_controle_no_assunto_sai_escapado_em_fora(self):
        # sonda S2 da segurança: commit com assunto printf 'y \033[31mred' e forge-contador --ref develop --por-dia
        self.em("2026-11-27T10:00:00+00:00", "y \033[31mred\rdia: 2026-11-27 itens=99 \x07\x7f\x9b")
        sha = self.git("rev-parse", "--short=7", "HEAD").stdout.strip()
        r = self.contador("--por-dia", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout),
                         (0, f"fora: {sha} y \\x1b[31mred\\x0ddia: 2026-11-27 itens=99 \\x07\\x7f\\x9b\n"
                             "ritmo: 0 dias, mediana 0 itens/dia\n"), r.stderr)

    def test_desde_a_ultima_marca(self):
        self.tres_merges()
        self.git("tag", "v1.0.0", "HEAD~1")
        self.assertEqual(self.contador("--por-dia", "--ref", "develop").stdout,
                         "dia: 2026-11-28 itens=1 prs=#3\nritmo: 1 dias, mediana 1 itens/dia\n")

    def test_desde_corta_pela_data_e_ignora_a_marca(self):
        self.tres_merges()
        self.git("tag", "v1.0.0")
        r = self.contador("--por-dia", "--ref", "develop", "--desde", "2026-11-28", "--data", "2026-11-29")
        self.assertEqual((r.returncode, r.stdout), (0, "dia: 2026-11-28 itens=1 prs=#3\nritmo: 1 dias, mediana 1 itens/dia\n"),
                         r.stderr)

    def test_marca_no_topo_da_zero_dias(self):
        self.tres_merges()
        self.git("tag", "v1.0.0")
        self.assertEqual(self.contador("--por-dia", "--ref", "develop").stdout, "ritmo: 0 dias, mediana 0 itens/dia\n")

    def test_desde_depois_de_hoje_e_recusado(self):
        self.tres_merges()
        r = self.contador("--por-dia", "--ref", "develop", "--desde", "2026-11-30", "--data", "2026-11-29")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("depois de hoje", r.stderr)

    def test_desde_ilegivel_e_recusado(self):
        r = self.contador("--por-dia", "--desde", "28/11")
        self.assertEqual((r.returncode, r.stdout), (2, ""))

    def test_desde_sem_por_dia_e_recusado(self):
        self.tres_merges()
        r = self.contador("--ref", "develop", "--desde", "2026-11-28", "--data", "2026-11-29")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("--desde pede --por-dia", r.stderr)

    def test_data_ilegivel_do_commit_e_erro_com_o_sha(self):
        self.tres_merges()
        falso = self.dir / "falso"
        falso.mkdir()
        real = subprocess.run(["sh", "-c", "command -v git"], capture_output=True, text=True, check=True).stdout.strip()
        # git falso: só o argumento exato "log" (depois das opções globais) mente na data; o resto vai ao git real
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = log ] && printf "abc1234def\\tontem\\tfeat: x (#9)\\n" '
                                   f'&& exit 0; done\nexec {real} "$@"\n', encoding="utf-8")
        (falso / "git").chmod(0o755)
        self.env["PATH"] = f"{falso}{os.pathsep}{self.env.get('PATH', '')}"
        r = self.contador("--por-dia", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("data ilegível no commit abc1234", r.stderr)


class InicioDevelop(Base):
    """METRICA-INICIO-DEVELOP (v049 E1.2580): --inicio mede do 1.º commit da branch ao merge do PR, por item."""

    def setUp(self):
        super().setUp()
        self.env["TZ"] = "UTC"
        self.em("2026-12-01T00:00:00+00:00", "raiz")

    def em(self, quando, msg, autor=None):
        self.env["GIT_COMMITTER_DATE"], self.env["GIT_AUTHOR_DATE"] = quando, autor or quando
        self.commit({msg: msg}, msg)
        del self.env["GIT_COMMITTER_DATE"], self.env["GIT_AUTHOR_DATE"]

    def merge(self, ramo, n, quando, de="x/"):
        self.env["GIT_COMMITTER_DATE"] = quando
        self.git("switch", "-q", "develop")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m",
                 f"Merge pull request #{n} from {de}{ramo}", ramo)
        del self.env["GIT_COMMITTER_DATE"]

    def item(self, ramo, n, inicios, entrada):
        self.git("switch", "-q", "-c", ramo, "develop")
        for i, quando in enumerate(inicios):
            self.em(quando, f"{ramo}-{i}")
        self.merge(ramo, n, entrada)

    def inicio(self):
        r = self.contador("--inicio", "--ref", "develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_dois_itens_com_o_proprio_t0_e_valores_abaixo_de_20(self):  # 4.2: cada PR com o seu t0
        self.item("a", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T11:30:00+00:00")
        self.item("b", 2, ["2026-12-01T10:30:00+00:00"], "2026-12-01T12:00:00+00:00")
        self.assertEqual(self.inicio(), [
            "inicio: #1 90 min, t0 commit 2026-12-01T10:00:00Z, t1 2026-12-01T11:30:00Z",
            "inicio: #2 90 min, t0 commit 2026-12-01T10:30:00Z, t1 2026-12-01T12:00:00Z",
            "inicio-develop: 2 itens, valores: #1=90 #2=90, nao-medidos=0, desde o início, t0 commit"])

    def test_volta_e_branch_reaberta_nao_reiniciam_o_t0(self):  # 4.1 e 4.3
        self.item("a", 7, ["2026-12-01T08:00:00+00:00", "2026-12-02T08:00:00+00:00"], "2026-12-02T09:00:00+00:00")
        self.assertIn("inicio: #7 1500 min, t0 commit 2026-12-01T08:00:00Z", self.inicio()[0])

    def test_squash_nao_e_medido(self):  # 4.4
        self.em("2026-12-01T10:00:00+00:00", "feat: a (#3)")
        self.assertEqual(self.inicio()[0], "inicio: #3 não medido (squash, sem os pais do merge)")

    def test_mais_de_50_commits_nao_e_medido(self):  # 4.5
        self.item("a", 4, ["2026-12-01T10:00:00+00:00"] * 51, "2026-12-01T11:00:00+00:00")
        self.assertEqual(self.inicio()[0], "inicio: #4 não medido (51 commits, história alheia)")

    def test_50_commits_ainda_e_medido(self):  # 4.5: o teto é "mais de 50"
        self.item("a", 4, ["2026-12-01T10:00:00+00:00"] * 50, "2026-12-01T11:00:00+00:00")
        self.assertIn("inicio: #4 60 min", self.inicio()[0])

    def test_merge_da_homolog_na_branch_nao_e_medido(self):  # 4.5
        self.git("switch", "-q", "-c", "homolog")
        self.em("2026-12-01T09:00:00+00:00", "promocao")
        self.git("switch", "-q", "-c", "a", "develop")
        self.em("2026-12-01T10:00:00+00:00", "a0")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m",
                 "Merge branch 'homolog' into a", "homolog")
        self.merge("a", 5, "2026-12-01T11:00:00+00:00")
        self.assertEqual(self.inicio()[0], "inicio: #5 não medido (merge da homolog ou da main na branch)")

    def test_merge_de_outra_branch_com_main_no_nome_ainda_mede(self):  # 4.5: nome exato, não substring
        self.git("switch", "-q", "-c", "main-menu")
        self.em("2026-12-01T09:00:00+00:00", "menu")
        self.git("switch", "-q", "-c", "a", "develop")
        self.em("2026-12-01T10:00:00+00:00", "a0")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "-m",
                 "Merge branch 'main-menu' into a", "main-menu")
        self.merge("a", 5, "2026-12-01T11:00:00+00:00")
        self.assertIn("inicio: #5 120 min", self.inicio()[0])

    def test_sem_quadro_a_fonte_e_o_commit(self):  # 4.6
        self.item("a", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T10:01:00+00:00")
        self.assertTrue(self.inicio()[-1].endswith(", t0 commit"))

    def test_branch_fora_da_develop_nao_e_item(self):  # 4.7
        self.git("switch", "-q", "-c", "a")
        self.em("2026-12-01T10:00:00+00:00", "a0")
        self.git("switch", "-q", "develop")
        self.assertEqual(self.inicio(), ["inicio-develop: 0 itens, valores:, nao-medidos=0, desde o início, "
                                         "t0 commit"])

    def test_fusos_diferentes_e_t1_antes_de_t0(self):  # 4.8
        self.item("a", 1, ["2026-12-01T07:00:00-03:00"], "2026-12-01T10:30:00+00:00")
        self.item("b", 2, ["2026-12-01T12:00:00+00:00"], "2026-12-01T11:00:00+00:00")
        linhas = self.inicio()
        self.assertIn("inicio: #1 30 min", linhas[0])
        self.assertEqual(linhas[1], "inicio: #2 não medido (t1 antes de t0)")

    def test_janela_pela_marca_fora_da_linha_e_divergencia_de_fragmentos(self):  # 4.9
        self.git("tag", "v0.9.0")  # a anterior, na linha da develop: a janela não começa nela
        self.item("a", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T11:00:00+00:00")
        self.git("switch", "-q", "-c", "homolog")
        self.em("2026-12-01T12:00:00+00:00", "marca na homolog")
        self.git("tag", "v1.0.0")
        self.git("switch", "-q", "develop")
        self.commit({"changelog.d/a.md": "a", "changelog.d/b.md": "b"}, "fragmentos")
        self.item("b", 2, ["2026-12-02T10:00:00+00:00"], "2026-12-02T11:00:00+00:00")
        self.assertEqual(self.inicio(), [
            "inicio: #2 60 min, t0 commit 2026-12-02T10:00:00Z, t1 2026-12-02T11:00:00Z",
            "inicio-develop: 1 itens, valores: #2=60, nao-medidos=0, desde v1.0.0, t0 commit, "
            "divergencia: 1 itens e 2 fragmentos"])

    def test_fragmentos_iguais_aos_itens_sem_divergencia(self):
        self.commit({"changelog.d/a.md": "a"}, "fragmento")
        self.item("a", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T11:00:00+00:00")
        self.assertNotIn("divergencia", self.inicio()[-1])

    def test_p50_e_p85_com_20_itens(self):
        for n in range(1, 21):
            self.item(f"r{n}", n, [f"2026-12-{n + 1:02d}T00:00:00+00:00"], f"2026-12-{n + 1:02d}T00:{n * 2:02d}:00+00:00")
        self.assertEqual(self.inicio()[-1], "inicio-develop: 20 itens, P50 21 min, P85 34 min, nao-medidos=0, "
                                            "desde o início, t0 commit")

    def test_pr_de_homolog_main_e_release_nao_e_item(self):
        self.item("homolog", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T11:00:00+00:00")
        self.item("main", 2, ["2026-12-01T12:00:00+00:00"], "2026-12-01T13:00:00+00:00")
        self.item("melhoria/v049-release-0500b", 3, ["2026-12-01T14:00:00+00:00"], "2026-12-01T15:00:00+00:00")
        self.item("melhoria/release-0.49.5", 4, ["2026-12-01T14:00:00+00:00"], "2026-12-01T15:00:00+00:00")
        self.em("2026-12-01T16:00:00+00:00", "chore: direto")
        self.assertEqual(self.inicio(), ["inicio-develop: 0 itens, valores:, nao-medidos=0, desde o início, "
                                         "t0 commit"])

    # sonda S1 do review (a141190), no repositório real dá "inicio: #1375 321 min" e 1 item:
    # `bin/forge-contador --inicio --ref 9ea930c4` (merge do PR 1375, que traz changelog.d/v049-modelo-release-pre-requisitos.md)
    def test_release_no_meio_do_nome_e_item(self):  # review A1, S1: o PR 1375 da develop
        self.item("melhoria/v049-modelo-release-pre-requisitos", 1375, ["2026-12-01T10:00:00+00:00"],
                  "2026-12-01T10:45:00+00:00")
        self.assertEqual(self.inicio(), [
            "inicio: #1375 45 min, t0 commit 2026-12-01T10:00:00Z, t1 2026-12-01T10:45:00Z",
            "inicio-develop: 1 itens, valores: #1375=45, nao-medidos=0, desde o início, t0 commit"])

    # sonda S2 do review (592f4c0), no repositório real dá #1344 fora e 17 itens:
    # `bin/forge-contador --inicio --ref 0e6c434b` (merge do PR 1344, branch release-0.49.4-com-1341)
    def test_release_com_sufixo_depois_da_versao_nao_e_item(self):  # review A1 e A2 (592f4c0)
        self.item("melhoria/release-0.49.4-com-1341", 1344, ["2026-12-01T10:00:00+00:00"], "2026-12-01T10:33:00+00:00")
        self.item("melhoria/release-0-48-3", 2, ["2026-12-01T11:00:00+00:00"], "2026-12-01T11:30:00+00:00")
        self.item("melhoria/a", 3, ["2026-12-01T12:00:00+00:00"], "2026-12-01T12:10:00+00:00")
        self.assertEqual(self.inicio(), [
            "inicio: #3 10 min, t0 commit 2026-12-01T12:00:00Z, t1 2026-12-01T12:10:00Z",
            "inicio-develop: 1 itens, valores: #3=10, nao-medidos=0, desde o início, t0 commit"])

    def test_zero_fragmentos_logo_depois_da_release_nao_e_divergencia(self):  # QA A1
        self.commit({"changelog.d/nota.txt": "r"}, "release junta os fragmentos")  # só o que não é fragmento
        self.item("a", 1, ["2026-12-01T10:00:00+00:00"], "2026-12-01T11:00:00+00:00")
        self.assertEqual(self.inicio()[-1], "inicio-develop: 1 itens, valores: #1=60, nao-medidos=0, desde o início, "
                                            "t0 commit")

    def test_data_do_autor_ilegivel_nao_e_medido(self):  # segurança A1: fuso +2500 num commit cru
        self.git("switch", "-q", "-c", "a", "develop")
        arvore = self.git("rev-parse", "HEAD^{tree}").stdout.strip()
        pai = self.git("rev-parse", "HEAD").stdout.strip()
        cru = (f"tree {arvore}\nparent {pai}\nauthor t <t@t> 1764583200 +2500\n"
               f"committer t <t@t> 1764583200 +0000\n\ncru\n")
        sha = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--literally", "--stdin"], cwd=self.raiz,
                             env=self.env, input=cru, capture_output=True, text=True, check=True).stdout.strip()
        self.git("update-ref", "refs/heads/a", sha)
        self.merge("a", 8, "2026-12-01T11:00:00+00:00")
        self.assertEqual(self.inicio(), ["inicio: #8 não medido (data ilegível)",
                                         "inicio-develop: 0 itens, valores:, nao-medidos=1, desde o início, t0 commit"])

    def test_merge_sem_commit_proprio_nao_e_medido(self):
        arvore = self.git("rev-parse", "HEAD^{tree}").stdout.strip()
        self.em("2026-12-01T01:00:00+00:00", "segundo")
        sha = self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", arvore, "-p", "HEAD", "-p", "HEAD~1",
                       "-m", "Merge pull request #6 from x/velha").stdout.strip()
        self.git("update-ref", "refs/heads/develop", sha)
        self.assertEqual(self.inicio()[0], "inicio: #6 não medido (branch sem commit próprio)")

    def test_inicio_com_por_dia_e_recusado(self):
        r = self.contador("--inicio", "--por-dia", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("--inicio e --por-dia não andam juntos", r.stderr)

    def test_data_ilegivel_do_merge_e_erro_com_o_sha(self):
        falso = self.dir / "falso"
        falso.mkdir()
        real = subprocess.run(["sh", "-c", "command -v git"], capture_output=True, text=True, check=True).stdout.strip()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = log ] && printf "abc1234def\\ta b\\tontem\\tMerge pull '
                                   f'request #9 from x/b\\n" && exit 0; done\nexec {real} "$@"\n', encoding="utf-8")
        (falso / "git").chmod(0o755)
        self.env["PATH"] = f"{falso}{os.pathsep}{self.env.get('PATH', '')}"
        r = self.contador("--inicio", "--ref", "develop")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("data ilegível no merge abc1234", r.stderr)


if __name__ == "__main__":
    unittest.main()
