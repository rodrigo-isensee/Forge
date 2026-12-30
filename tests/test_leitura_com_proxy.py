"""E900.1179: a leitura do `origin` (`git_lido`, `lista_fechada`) sai pelo proxy que o ambiente do git configura (`GIT_CONFIG_COUNT` ou o
`git -c`, em `GIT_CONFIG_PARAMETERS`); o resto do ambiente do git segue descartado. O proxy e o `origin` são do teste, em 127.0.0.1."""
import functools
import http.server
import os
import select
import shutil
import socket
import socketserver
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge_pareceres.py",)
METODO = ("http.proxyAuthMethod", "basic")


@functools.lru_cache(maxsize=None)
def fp():
    return carregar("forge_pareceres_com_proxy", RAIZ / "bin" / "forge_pareceres.py")


def por_contagem(*pares):
    return {"GIT_CONFIG_COUNT": str(len(pares))} | {
        f"GIT_CONFIG_{n}_{i}": v for i, par in enumerate(pares) for n, v in zip(("KEY", "VALUE"), par)}


def por_parametros(*pares):
    return {"GIT_CONFIG_PARAMETERS": " ".join(f"'{c}'='{v}'" for c, v in pares)}


class Tunel(socketserver.StreamRequestHandler):
    """O proxy que exige a senha já no primeiro CONNECT: sem ela, fecha sem responder, e o git não tem como negociar o método."""

    def handle(self):
        pedido, senha = self.rfile.readline().decode(), False  # `senha` é só se ela veio, sem valor: forge:exemplo
        while (linha := self.rfile.readline().strip()):
            senha |= linha.lower().startswith(b"proxy-authorization: basic ")
        self.server.chegou.append(senha)
        if not senha:
            return
        maquina, _, porta = pedido.split()[1].partition(":")
        with socket.create_connection((maquina, int(porta)), timeout=20) as destino:
            self.wfile.write(b"HTTP/1.1 200 ok\r\n\r\n")
            pontas = {self.connection: destino, destino: self.connection}
            while (prontas := select.select(list(pontas), [], [], 20)[0]):
                for ponta in prontas:
                    dados = ponta.recv(65536)
                    if not dados:
                        return
                    pontas[ponta].sendall(dados)


class LeituraComProxy(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="leitura-proxy-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        base = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"}
        self.env = sem_manutencao(base)
        ambiente = mock.patch.dict(os.environ, base, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.nu, self.repo = self.tmp / "r.git", self.tmp / "repo"
        self.git("init", "-q", "-b", "develop", str(self.repo), cwd=self.tmp)
        arquivo = self.repo / fp().LISTA_FECHADA
        arquivo.parent.mkdir()
        arquivo.write_text("[7]\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x")
        self.git("clone", "-q", "--bare", str(self.repo), str(self.nu), cwd=self.tmp)
        remoto_sem_manutencao(self.nu)
        self.git("update-server-info", cwd=self.nu)
        self.origem = self.no_ar(self.servidor_https())
        self.git("remote", "add", "origin", f"https://127.0.0.1:{self.origem}/r.git")
        self.proxy = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Tunel)
        self.proxy.chegou = []
        self.endereco = f"http://u:p@127.0.0.1:{self.no_ar(self.proxy)}"
        os.environ["https_proxy"] = self.endereco

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout

    def no_ar(self, servidor):
        servidor.handle_error = lambda *a: None
        servidor.daemon_threads = True
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        return servidor.server_address[1]

    def servidor_https(self):
        """O repositório por https, com um certificado que só a config global do usuário aceita."""
        cert, chave = self.tmp / "c.pem", self.tmp / "c.chave"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-days", "2",
                        "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", str(chave), "-out", str(cert)],
                       check=True, capture_output=True)
        self.git("config", "--global", "http.sslCAInfo", str(cert))

        class Repositorio(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Repositorio, directory=str(self.tmp)))
        contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        contexto.load_cert_chain(cert, chave)
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True, do_handshake_on_connect=False)
        return servidor

    def lida(self, ambiente):
        """O que a `lista_fechada` devolve com o `ambiente` a mais ou, na Recusa, o texto dela."""
        with mock.patch.dict(os.environ, ambiente):
            try:
                return fp().lista_fechada(str(self.repo))
            except fp().Recusa as e:
                return f"Recusa: {e}"

    def repassadas(self, ambiente):
        """Os pares que o `ambiente` acrescenta à config repassada."""
        def pares():
            env = fp().config_repassada(str(self.repo), {k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
            return [(env[f"GIT_CONFIG_KEY_{i}"], env[f"GIT_CONFIG_VALUE_{i}"]) for i in range(int(env["GIT_CONFIG_COUNT"]))]
        antes = pares()
        with mock.patch.dict(os.environ, ambiente):
            depois = pares()
        self.assertEqual(depois[:len(antes)], antes)
        return depois[len(antes):]

    def test_le_com_o_metodo_do_proxy_no_ambiente(self):
        for forma in (por_contagem, por_parametros):
            with self.subTest(forma=forma.__name__):
                self.proxy.chegou.clear()
                self.assertEqual(self.lida(forma(METODO)), frozenset({7}))
                self.assertEqual(set(self.proxy.chegou), {True})

    def test_le_com_o_endereco_do_proxy_no_ambiente_do_git(self):
        """O do ambiente do git vence o da config global, como no git."""
        del os.environ["https_proxy"]
        self.git("config", "--global", "http.proxy", "http://127.0.0.1:1")
        self.assertEqual(self.lida(por_parametros(METODO, ("http.proxy", self.endereco))), frozenset({7}))
        self.assertEqual(set(self.proxy.chegou), {True})

    def test_sem_a_chave_recusa(self):
        """O proxy de mentira só deixa passar quem traz o método: sem isso, os outros casos não provam nada."""
        self.assertRegex(str(self.lida({})), "^Recusa: o origin não respondeu")
        self.assertEqual(set(self.proxy.chegou), {False})

    def test_origin_que_nao_responde_recusa_com_o_proxy_certo(self):
        self.git("remote", "set-url", "origin", f"https://127.0.0.1:{self.origem}/nao-existe.git")
        self.assertRegex(str(self.lida(por_parametros(METODO))), "^Recusa: o origin não respondeu")
        self.assertIn(True, self.proxy.chegou)

    def test_so_as_chaves_do_proxy_passam(self):
        incluido = self.tmp / "incluido"
        self.git("config", "--file", str(incluido), "http.proxy", "http://incluido.invalid")
        do_proxy = [("http.proxyauthmethod", "basic"), ("http.proxy", "http://a.invalid"),
                    ("http.https://b.invalid.proxy", "http://c.invalid")]
        fora = [(c, "x") for c in (
            "url.https://d.invalid/.insteadOf", "remote.origin.url", "remote.origin.proxy", "credential.helper",
            "credential.https://b.invalid.helper", "core.sshCommand", "core.askPass", "alias.x", "safe.directory", "http.extraHeader",
            "http.sslVerify", "http.sslCAInfo", "http.proxySSLKey", "http.cookieFile", "http.proxyx", "xhttp.proxy")]
        fora.append(("include.path", str(incluido)))
        for forma in (por_contagem, por_parametros):
            with self.subTest(forma=forma.__name__):
                self.assertEqual(self.repassadas(forma(*fora, *do_proxy)), do_proxy)

    def test_a_config_da_copia_nao_passa_por_do_ambiente(self):
        """Nem a da cópia onde a leitura roda, nem a dos arquivos que o ambiente aponta. Pela função, e não pela diferença das
        `repassadas`: o par da cópia estaria nos dois lados e sumiria dela."""
        self.git("config", "http.proxy", "http://copia.invalid")
        outro = self.tmp / "outro"
        self.git("config", "--file", str(outro), "http.proxy", "http://outro.invalid")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.repo / ".git"), "GIT_CONFIG_GLOBAL": str(outro),
                                          "GIT_CONFIG_SYSTEM": str(outro), "GIT_CONFIG_NOSYSTEM": "0"}):
            self.assertEqual(fp().proxy_do_ambiente(str(self.repo), env), [])

    def test_o_insteadof_do_ambiente_nao_desvia_o_origin(self):
        desvio = (f"url.{self.tmp}/nao-existe.insteadOf", f"https://127.0.0.1:{self.origem}/r.git")
        self.assertEqual(self.lida(por_parametros(METODO, desvio)), frozenset({7}))


if __name__ == "__main__":
    unittest.main()
