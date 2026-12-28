"""GIT-LIDO-CONFIG-DA-COPIA (v049 E1.4219): a leitura de rede das ferramentas (`git_lido`, `git()` do forge-check e forge-contador) usa
o proxy, o TLS e as demais chaves http do usuário, não os da config da cópia, nem os ganchos que ela define. Servidores e repositórios
só do teste, em 127.0.0.1."""
import base64
import contextlib
import functools
import http.server
import io
import os
import re
import shutil
import socketserver
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado, sem_manutencao  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
COBRE = ("bin/forge-contador",)  # o que o mapa do forge-testes não lê daqui
LER, BUSCAR = ("ls-remote", "origin", "refs/heads/develop"), ("fetch", "-q", "origin", "develop")
SENHA = "Basic " + base64.b64encode(b"u:DONO").decode()


def versao_do_git():
    texto = subprocess.run(["git", "--version"], capture_output=True, text=True, env=sem_git_herdado()).stdout
    return tuple(int(n) for n in re.findall(r"\d+", texto)[:2])


class RedeSemHttpDaCopia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()
        cls.fp = cls.fc.modulo_do_bin("forge_pareceres")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rede-http-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home, self.autor, self.nu, self.rep = (self.tmp / n for n in ("home", "autor", "r.git", "rep"))
        self.home.mkdir()
        self.usuario = self.home / ".gitconfig"
        ambiente = sem_manutencao({"PATH": os.environ["PATH"], "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"})
        troca = mock.patch.dict(os.environ, ambiente, clear=True)
        troca.start()
        self.addCleanup(troca.stop)
        self.git("init", "-q", "-b", "develop", str(self.autor))
        self.commitar()
        self.git("clone", "-q", "--bare", str(self.autor), str(self.nu))
        remoto_sem_manutencao(self.nu)
        self.git("clone", "-q", str(self.nu), str(self.rep))
        self.pedidos, self.estranho = [], []
        self.cert = self.certificado("dono")
        self.porta = self.servir(self.cert)
        self.url = f"https://127.0.0.1:{self.porta}"
        self.git("config", "remote.origin.url", f"{self.url}/r.git", cwd=self.rep)
        self.do_usuario("http.sslCAInfo", self.cert)
        self.desvio = f"http://127.0.0.1:{self.escuta(self.estranho)}"  # o proxy que só a cópia define

    # montagem

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.tmp, check=True, capture_output=True, text=True,
                              env=sem_manutencao()).stdout.strip()

    def git_comum(self, *args):
        """O comando sem proteção, na cópia: o caso só prova algo se ali a chave vale."""
        return subprocess.run(["git", *args], cwd=self.rep, capture_output=True, stdin=subprocess.DEVNULL, timeout=60,
                              env=sem_manutencao()).returncode

    def commitar(self):
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c", cwd=self.autor)

    def avancar(self):
        """Um commit que a cópia ainda não tem, no servidor."""
        self.commitar()
        self.git("push", "-q", str(self.nu), "develop", cwd=self.autor)
        self.git("update-server-info", cwd=self.nu)
        self.novo = self.git("rev-parse", "HEAD", cwd=self.autor)

    def copia(self, chave, valor):
        self.git("config", "--add", chave, str(valor), cwd=self.rep)

    def do_usuario(self, chave, valor):
        self.git("config", "--file", str(self.usuario), "--add", chave, str(valor))

    def certificado(self, nome):
        cert, chave = self.tmp / f"{nome}.pem", self.tmp / f"{nome}.chave"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-days", "2",
                        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1,DNS:exemplo.invalid", "-keyout", str(chave),
                        "-out", str(cert)], check=True, capture_output=True)
        return cert

    def no_ar(self, servidor):
        servidor.handle_error = lambda *a: None  # o cliente que recusa o certificado fecha no meio
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        return servidor.server_address[1]

    def servir(self, cert):
        """A porta de um servidor https com o repositório; com `self.exigida`, só responde a ela."""
        caso, self.exigida = self, None

        class Repositorio(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                caso.pedidos.append(dict(self.headers))
                if caso.exigida and self.headers.get("Authorization") != caso.exigida:
                    self.send_response(401)
                    self.send_header("WWW-Authenticate", 'Basic realm="r"')
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                super().do_GET()

            def end_headers(self):
                self.send_header("Set-Cookie", "a=b; Max-Age=999")
                super().end_headers()

            def log_message(self, *args):
                pass

        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Repositorio, directory=str(self.tmp)))
        contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        contexto.load_cert_chain(cert, cert.with_suffix(".chave"))
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True, do_handshake_on_connect=False)
        return self.no_ar(servidor)

    def escuta(self, chegou):
        """A porta de quem só anota a conexão e a fecha."""
        class Anota(socketserver.BaseRequestHandler):
            def handle(self):
                chegou.append(self.client_address)

        return self.no_ar(socketserver.ThreadingTCPServer(("127.0.0.1", 0), Anota))

    # as leituras

    def leituras(self):
        """(nome, certo) das três ferramentas, cada uma com um commit novo a buscar."""
        for nome, git in (("git_lido", self.fp.git_lido), ("forge-check", self.fc.git)):
            self.avancar()
            erro = io.StringIO()
            with contextlib.redirect_stderr(erro):
                lido, busca = git(str(self.rep), *LER), git(str(self.rep), *BUSCAR)
            self.erro = erro.getvalue()
            if nome == "git_lido":
                self.erro_do_lido = self.erro
            yield nome, (lido[0], lido[1].split("\t")[0], busca[0]) == (0, self.novo, 0)
        self.avancar()
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-contador"), "--raiz", str(self.rep)], capture_output=True,
                           text=True, timeout=60)
        self.erro = r.stderr
        yield "forge-contador", r.returncode == 0 and self.novo[:12] in r.stdout

    def confere(self, certo=True):
        for nome, veio in self.leituras():
            with self.subTest(leitura=nome):
                self.assertEqual((veio, self.estranho), (certo, []), self.erro)

    # o que a cópia define não vale

    def test_proxy_da_copia(self):
        for chave in ("http.proxy", f"http.{self.url}.proxy", "remote.origin.proxy"):
            with self.subTest(chave=chave):
                self.copia(chave, self.desvio)
                self.git_comum(*LER)
                self.assertTrue(self.estranho, "o git comum não usou o proxy da cópia; o caso não prova nada")
                self.estranho.clear()
                self.confere()
                self.git("config", "--unset", chave, cwd=self.rep)

    def test_proxy_da_copia_por_include_e_na_worktree(self):
        incluido = self.tmp / "incluido"
        incluido.write_text(f"[http]\n\tproxy = {self.desvio}\n", encoding="utf-8")
        self.copia("include.path", incluido)
        self.confere()
        self.git("config", "--unset", "include.path", cwd=self.rep)
        self.copia("extensions.worktreeConfig", "true")
        self.git("config", "--worktree", "http.proxy", self.desvio, cwd=self.rep)
        self.confere()

    def test_certificado_que_so_a_copia_aceita(self):
        """O servidor cujo certificado o usuário não aceita segue recusado."""
        outro = self.certificado("outro")
        endereco = f"https://127.0.0.1:{self.servir(outro)}"
        self.git("config", "remote.origin.url", f"{endereco}/r.git", cwd=self.rep)
        self.confere(certo=False)
        self.assertEqual(self.erro_do_lido, "")  # sem chave da cópia, não há o que avisar
        for chave, valor in (("http.sslVerify", "false"), (f"http.{endereco}.sslVerify", "false"), ("http.sslCAInfo", outro)):
            with self.subTest(chave=chave):
                self.copia(chave, valor)
                self.pedidos.clear()
                self.git_comum(*LER)
                self.assertTrue(self.pedidos, "o git comum não chegou ao servidor; o caso não prova nada")
                self.pedidos.clear()
                self.confere(certo=False)
                self.assertEqual(self.pedidos, [])
                for erro in (self.erro, self.erro_do_lido):  # o erro diz a chave que não valeu e o próximo passo
                    self.assertRegex(erro, r"http\.(\(\.\.\.\)\.)?ssl")
                    self.assertIn("grave a chave na sua config", erro)
                self.git("config", "--unset", chave, cwd=self.rep)

    def test_chave_do_usuario_sem_valor(self):
        """A chave booleana gravada sem valor vale `true`, para o usuário e para a cópia."""
        self.git("config", "remote.origin.url", f"https://127.0.0.1:{self.servir(self.certificado('outro'))}/r.git", cwd=self.rep)
        base = self.usuario.read_text(encoding="utf-8")
        self.usuario.write_text(f"{base}[http]\n\tsslVerify\n", encoding="utf-8")
        self.copia("http.sslVerify", "false")
        self.assertEqual(self.pares(), [("http.sslverify", "true")])
        self.git_comum(*LER)
        self.assertTrue(self.pedidos, "o git comum não chegou ao servidor; o caso não prova nada")
        self.pedidos.clear()
        self.confere(certo=False)
        self.assertEqual(self.pedidos, [])
        self.git("config", "--unset", "http.sslVerify", cwd=self.rep)
        local = self.rep / ".git" / "config"
        local.write_text(local.read_text(encoding="utf-8") + "[http]\n\tsslVerify\n", encoding="utf-8")
        self.usuario.write_text(f"{base}[http]\n\tsslVerify = false\n", encoding="utf-8")
        self.assertEqual(self.pares(), [])

    def test_endereco_resolvido_pela_copia(self):
        self.git("config", "remote.origin.url", f"https://exemplo.invalid:{self.porta}/r.git", cwd=self.rep)
        self.copia("http.curloptResolve", f"exemplo.invalid:{self.porta}:127.0.0.1")
        self.avancar()
        self.assertEqual(self.git_comum(*LER), 0, "o git comum não chegou ao servidor; o caso não prova nada")
        self.pedidos.clear()
        self.confere(certo=False)
        self.assertEqual(self.pedidos, [])

    def test_arquivo_de_cookies_da_copia(self):
        arquivo = self.tmp / "cookies"
        arquivo.write_text("", encoding="utf-8")
        self.copia("http.cookieFile", arquivo)
        self.copia("http.saveCookies", "true")
        self.avancar()
        self.git_comum(*LER)
        self.assertTrue(arquivo.read_text(encoding="utf-8"), "o git comum não gravou o arquivo; o caso não prova nada")
        arquivo.write_text("", encoding="utf-8")
        self.confere()
        self.assertEqual(arquivo.read_text(encoding="utf-8"), "")

    def test_gancho_da_config_da_copia(self):
        """O git comum só o roda da versão 2.54 em diante; antes dela, o caso confere que a leitura segue."""
        marca = self.tmp / "marca"
        self.copia("hook.g.event", "reference-transaction")
        self.copia("hook.g.command", f"touch {marca}")
        self.avancar()
        self.git_comum(*BUSCAR)
        self.assertEqual(marca.exists(), versao_do_git() >= (2, 54), "o git comum tem de rodar o gancho para o caso provar algo")
        marca.unlink(missing_ok=True)
        self.confere()
        self.assertFalse(marca.exists())

    def test_gancho_desligado_pelo_nome_em_qualquer_git(self):
        """Também o que o usuário define e a cópia completa; o que a cópia não cita fica como está."""
        self.do_usuario("hook.do.usuario.event", "reference-transaction")
        self.assertEqual(self.pares(), [])
        self.copia("hook.do.usuario.command", "x")
        self.copia("hook.g.event", "reference-transaction")
        self.assertEqual((self.pares(), self.nomes), ([("hook.do.usuario.event", ""), ("hook.g.event", "")], []))

    def test_config_ilegivel_nao_roda(self):
        """Só a leitura com escopo falha: o `git_lido` recusa, sem falar com o servidor."""
        pasta, git = self.tmp / "bin", shutil.which("git")
        pasta.mkdir()
        (pasta / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = --show-scope ] && exit 2; done\nexec "{git}" "$@"\n', encoding="utf-8")
        (pasta / "git").chmod(0o755)
        self.avancar()
        self.assertEqual(self.fp.git_lido(str(self.rep), *LER), (0, f"{self.novo}\trefs/heads/develop\n"))
        self.pedidos.clear()
        with mock.patch.dict(os.environ, {"PATH": f"{pasta}{os.pathsep}{os.environ['PATH']}"}):
            for args in (LER, BUSCAR):
                with self.subTest(comando=args[0]):
                    self.assertEqual((self.fp.git_lido(str(self.rep), *args), self.pedidos), ((128, ""), []))

    # o que é do usuário segue valendo

    def test_proxy_do_usuario(self):
        """Pela config e pelo ambiente, com e sem um proxy na cópia."""
        dele = []
        proxy = f"http://127.0.0.1:{self.escuta(dele)}"
        for na_copia in ("", "http.proxy", f"http.{self.url}.proxy", "remote.origin.proxy"):
            if na_copia:
                self.copia(na_copia, self.desvio)
            for ambiente in ({}, {"https_proxy": proxy}):
                if not ambiente:
                    self.do_usuario("http.proxy", proxy)
                with mock.patch.dict(os.environ, ambiente):
                    for nome, veio in self.leituras():
                        with self.subTest(na_copia=na_copia, ambiente=sorted(ambiente), leitura=nome):
                            self.assertEqual((veio, bool(dele), self.estranho), (False, True, []))
                        dele.clear()
                        self.estranho.clear()
                if not ambiente:
                    self.git("config", "--file", str(self.usuario), "--unset", "http.proxy")
            if na_copia:
                self.git("config", "--unset", na_copia, cwd=self.rep)

    def test_credencial_do_usuario(self):
        self.exigida, campo = SENHA, "password"  # à parte: a linha não tem a forma de credencial que o detector acusa
        self.do_usuario("credential.helper", f'"!f() {{ echo username=u; echo {campo}=DONO; }}; f"'.strip('"'))
        for chave, valor in (("http.proxy", self.desvio), ("http.emptyAuth", "true"), ("http.proactiveAuth", "none")):
            self.copia(chave, valor)
        self.confere()

    def test_chave_inofensiva_da_copia_nao_quebra(self):
        for nome in ("postBuffer", "maxRequests", "minSessions", "lowSpeedLimit", "lowSpeedTime", "keepAliveIdle", "keepAliveInterval",
                     "keepAliveCount", "maxRetries", "retryAfter", "maxRetryTime"):  # as três últimas, só no git 2.54 ou mais novo
            self.copia(f"http.{nome}", "7")
        self.copia("http.userAgent", "outro")
        self.copia("http.version", "HTTP/1.1")
        self.confere()
        self.assertEqual(self.erro_do_lido, "")
        self.assertEqual({p["User-Agent"].split("/")[0] for p in self.pedidos}, {"git"})

    def pares(self, comando=BUSCAR, **ambiente):
        """[(chave, valor)] que o ponto comum põe no comando do forge-check e do forge-contador."""
        opcoes, _, env, self.nomes = self.fp.rede_do_usuario(str(self.rep), (), [], comando, {**os.environ, **ambiente}, 30)
        pares = (o.removeprefix(b"--config-env=").rpartition(b"=") for o in opcoes)
        return [(nome.decode(), os.fsdecode(env[variavel.decode()])) for nome, _, variavel in pares]

    def test_valor_de_cada_chave(self):
        """O do usuário para o endereço do `origin`; sem ele, o padrão do git; a cópia que só restringe segue valendo."""
        for copia, usuario, espera in (
                ((("http.sslVerify", "false"),), (), [("http.sslverify", "true")]),
                ((("http.sslVerify", "false"),), (("http.sslVerify", "false"),), [("http.sslverify", "false")]),
                ((("http.sslVerify", "True"),), (("http.sslVerify", "false"),), []),
                ((("http.followRedirects", "false"),), (), []),
                ((("http.followRedirects", "true"),), (), [("http.followredirects", "initial")]),
                ((("http.proxy", "x"),), ((f"http.{self.url}.proxy", "a"), ("http.proxy", "b"), ("http.https://outro.invalid.proxy", "c")),
                 [("http.proxy", "a")]),
                ((("remote.origin.proxy", "x"),), (("remote.origin.proxy", "a"), ("http.proxy", "b")), [("remote.origin.proxy", "a")]),
                ((("http.curloptResolve", "x"),), (("http.curloptResolve", "a"), ("http.curloptResolve", "b")),
                 [("http.curloptresolve", ""), ("http.curloptresolve", "a"), ("http.curloptresolve", "b")]),
                ((("http.extraHeader", "X-Teste: sim"),), (), [])):  # a credencial que o checkout do CI grava na cópia
            with self.subTest(copia=copia, usuario=usuario):
                local, dele = (self.rep / ".git" / "config").read_text(encoding="utf-8"), self.usuario.read_text(encoding="utf-8")
                for par in copia:
                    self.copia(*par)
                for par in usuario:
                    self.do_usuario(*par)
                self.assertEqual(self.pares(), espera)
                (self.rep / ".git" / "config").write_text(local, encoding="utf-8")
                self.usuario.write_text(dele, encoding="utf-8")

    def test_proxy_do_ambiente_pelo_protocolo(self):
        self.copia("http.proxy", "x")
        todos = {"https_proxy": "s", "HTTPS_PROXY": "S", "http_proxy": "h", "all_proxy": "a", "ALL_PROXY": "A"}
        for tirar, espera in (((), "s"), (("https_proxy",), "S"), (("https_proxy", "HTTPS_PROXY"), "a")):
            with self.subTest(espera=espera):
                self.assertEqual(self.pares(**{k: v for k, v in todos.items() if k not in tirar}), [("http.proxy", espera)])
        self.copia("remote.outro.url", "http://exemplo.invalid/r")  # o remoto pedido, não o padrão da cópia
        self.assertEqual(self.pares(("fetch", "-q", "outro", "develop"), **todos), [("http.proxy", "h")])
        self.git("config", "remote.origin.url", "http://exemplo.invalid/r", cwd=self.rep)
        self.assertEqual(self.pares(**todos), [("http.proxy", "h")])
        self.assertEqual(self.pares(), [("http.proxy", "")])


if __name__ == "__main__":
    unittest.main()
