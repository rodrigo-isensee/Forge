"""E900.954: o hook `parecer` lê o remoto pelo mesmo git das outras ferramentas (o `git()` do bin/forge-check). Sem rede: remoto
local atrás de um `ssh` falso, `gh` falso e, no https, um proxy local fechado."""
import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "hooks"))
import test_hook_promocao_sai_do_rascunho as saida  # noqa: E402  (o módulo: a promoção de brinquedo, sem herdar os testes dele)

import parecer  # noqa: E402

HOOKS = AQUI.parent / "hooks"
REDE = {"ls-remote", "fetch", "push", "pull", "clone"}
PONTOS_COMUNS = {"git", "git_na_promocao"}  # o segundo só chama o primeiro
LANCAM = {"run", "Popen", "call", "check_call", "check_output", "rodar", "rodar_na_promocao", "lido_como_json", "git_da_copia"}


def chamadas_de_rede(fonte):
    """(pelo git comum, fora dele): as linhas de `fonte` que passam um subcomando de rede do git a quem roda programa."""
    comuns, fora = [], []
    for no in ast.walk(ast.parse(fonte)):
        if not isinstance(no, ast.Call):
            continue
        nome = getattr(no.func, "id", getattr(no.func, "attr", ""))
        if nome not in PONTOS_COMUNS | LANCAM:
            continue
        textos = [c.value for a in [*no.args, *no.keywords] for c in ast.walk(a)
                  if isinstance(c, ast.Constant) and isinstance(c.value, str)]
        if REDE & {palavra for texto in textos for palavra in texto.split()}:
            (comuns if nome in PONTOS_COMUNS else fora).append(no.lineno)
    return comuns, fora


class RedeDosHooks(unittest.TestCase):
    def test_todo_hook_usa_o_git_comum_na_rede(self):
        lidos = {arquivo.name: chamadas_de_rede(arquivo.read_text(encoding="utf-8")) for arquivo in HOOKS.glob("*.py")}
        self.assertGreater(len(lidos), 5)
        self.assertEqual({nome: fora for nome, (_, fora) in lidos.items() if fora}, {})
        self.assertEqual(len(lidos["parecer.py"][0]), 1)  # a leitura do remoto na promoção: a busca não está vazia

    def test_a_busca_acha_as_formas_diretas(self):
        for fonte in ('subprocess.run(["git", "fetch", "origin"])', 'subprocess.run("git ls-remote origin", shell=True)',
                      'subprocess.Popen(args=["git", "-C", raiz, "push"])', 'git_da_copia(copia, "pull")',
                      'rodar_na_promocao(raiz, ["git", "ls-remote", "origin", *refs], "o remoto", timeout=8)'):
            with self.subTest(fonte=fonte):
                self.assertEqual(chamadas_de_rede(fonte), ([], [1]))
        self.assertEqual(chamadas_de_rede('git(raiz, "ls-remote", "origin")'), ([1], []))
        self.assertEqual(chamadas_de_rede('git(raiz, "remote", "get-url", "origin")'), ([], []))


class ConfigDaCopia(saida.Promocao):
    """A rede é a do usuário, e a promoção honesta passa com qualquer config de rede na cópia."""

    def setUp(self):
        super().setUp()
        self.marca = self.tmp / "marca"
        self.programa = self.tmp / "bin" / "da-copia"
        self.programa.write_text(f'#!/bin/sh\ntouch "{self.marca}"\nexit 1\n', encoding="utf-8")
        self.programa.chmod(0o755)

    def test_ssh(self):
        self.pronta()
        self.marcar()
        for chave in ("core.sshCommand", "remote.origin.uploadpack"):
            self.git("config", chave, str(self.programa))
            with self.subTest(chave=chave):
                r = self.hook(saida.PRONTO)
                self.assertFalse(self.marca.exists())
                self.assertEqual(r.returncode, 0, r.stderr)
            self.git("config", "--unset", chave)
            self.marca.unlink(missing_ok=True)

    def test_https(self):
        self.pronta()
        self.marcar()
        self.git("remote", "set-url", "origin", "https://github.com/rodrigo-isensee/Forge")
        self.git("config", "--global", "http.proxy", "http://usuario@127.0.0.1:1")  # pede a senha antes de conectar
        self.git("config", "credential.helper", str(self.programa))
        r = self.hook(saida.PRONTO)
        self.assertFalse(self.marca.exists())
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("não li o remoto: falta a credencial do seu usuário", r.stderr)
        self.assertNotIn("127.0.0.1", r.stderr)  # nem o erro cru do git nem o endereço


REPO = "rodrigo-isensee/Forge"
# Endereço do `origin` → o hook inteiro: forma nova entra como uma linha. `{r}` é o repositório e `{h}`, o host com ele; a chave é a
# sonda ou a classe da forma
RECUSADOS = {
    "promoção honesta em cópia de brinquedo, com o origin ssh com esquema e caractere codificado na parte do usuário": (
        "ssh://outro.invalid%2F@{h}", "ssh://outro.invalid%2f@{h}", "ssh://u%40outro.invalid%2F@{h}", "ssh://outro.invalid%3A22%2F@{h}",
        "ssh://outro.invalid%23@{h}", "ssh://outro.invalid%3F@{h}", "ssh://outro.invalid%5C@{h}", "ssh://%2Foutro.invalid@{h}",
        "ssh://outro.invalid%0A@{h}", "ssh://%5Boutro.invalid%5D@{h}", "ssh://%67it@{h}"),
    "promoção honesta em cópia de brinquedo, com o origin ssh, com e sem esquema, e delimitador de host na parte do usuário": (
        "ssh://[outro.invalid]@{h}", "[outro.invalid]@github.com:{r}", "ssh://outro.invalid:22@{h}", "outro.invalid:22@github.com:{r}",
        "[outro.invalid:22]@github.com:{r}", "ssh://git@outro.invalid@{h}", "git@outro.invalid@github.com:{r}"),
    "promoção honesta em cópia de brinquedo, origin ssh com esquema e usuário fora da forma normal (duas variantes)": (
        "ssh://[outro.invalid]x@{h}", "ssh://outro.invalid\\@{h}", "ssh://outro.invalid#@{h}", "ssh://outro.invalid?@{h}",
        "ssh://outro.invalid;@{h}", "ssh://outro.invalid @{h}", "ssh://outro.invalid\n@{h}", "ssh://-oProxyCommand=x@{h}",
        "ssh://-x@{h}", "ssh://@{h}"),
    "a mesma promoção, origin ssh sem esquema e usuário fora da forma normal": (
        "[outro.invalid]x@github.com:{r}", "outro.invalid\\@github.com:{r}", "outro.invalid#@github.com:{r}",
        "outro.invalid%2F@github.com:{r}", "outro.invalid @github.com:{r}", "outro.invalid\n@github.com:{r}", "-x@github.com:{r}",
        "@github.com:{r}"),
    "separador ou host fora da forma": (
        "ssh://git@github.com:{r}", "ssh://github.com:{r}", "https://github.com:{r}", "https://usuario@github.com:{r}",
        "git@{h}",  # sem o `:`, é uma pasta para o git
        "git@github.com:/{r}", "ssh://git@github.com:22/{r}", "ssh://git@[github.com]/{r}", "git@[github.com]:{r}",
        "ssh://git@github.com%2F{r}", "ssh://git@outro.invalid%2F{h}", "ssh://git@outro.invalid/{h}"),
    "https com delimitador na parte do usuário": ("https://outro.invalid#@{h}", "https://outro.invalid?@{h}", "https://outro.invalid/@{h}"),
    "outro esquema": ("http://{h}", "git://{h}", "git+ssh://git@{h}", "ssh+git://git@{h}", "ext::ssh://git@{h}", "file://{h}"),
}
FINAIS = ("", ".git", "/", ".git/")
ACEITOS = [base + fim for base in ("https://{h}", "https://usuario@{h}", "https://usuario:senha%2F%40@{h}", "ssh://{h}", "ssh://git@{h}",
                                   "git@github.com:{r}", "org-123@github.com:{r}") for fim in FINAIS]


class EnderecoLido(saida.Promocao):
    """O endereço conferido é o que a leitura do remoto usa. O `ssh` falso responde por qualquer host: sem a recusa, passaria."""
    FORA = "o origin desta cópia não é o repositório do Forge"

    def recusado_pelo_origin(self, **ambiente):
        r = self.hook(saida.PRONTO, **ambiente)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(self.FORA, r.stderr)
        self.assertNotIn("outro.invalid", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_tabela_de_enderecos(self):
        self.pronta()
        self.marcar()
        self.git("clone", "-q", "--mirror", str(self.remoto), str(self.proj / f"git@github.com/{REPO}"))
        self.git("config", "--global", "http.proxy", "http://127.0.0.1:1")  # o https aceito para aqui, sem rede
        destinos, ssh = self.tmp / "destinos", self.tmp / "bin" / "ssh-falso"
        ssh.write_text(ssh.read_text(encoding="utf-8").replace("#!/bin/sh\n", f'#!/bin/sh\nprintf "%s\\n" "$@" >> "{destinos}"\n'),
                       encoding="utf-8")
        for classe, forma in [*((c, f) for c, formas in RECUSADOS.items() for f in formas), *((None, f) for f in ACEITOS)]:
            url = forma.format(h=f"github.com/{REPO}", r=REPO)
            self.git("config", "remote.origin.url", url)
            destinos.unlink(missing_ok=True)
            with self.subTest(url=url, classe=classe):
                if classe:
                    self.recusado_pelo_origin()
                    self.assertFalse(destinos.exists())  # nem chegou a falar com o host
                    continue
                r = self.hook(saida.PRONTO)
                if url.startswith("https"):  # o origin passou: a recusa é da leitura
                    self.assertIn("não li o remoto", r.stderr)
                    self.assertNotIn(self.FORA, r.stderr)
                else:
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertRegex(destinos.read_text(encoding="utf-8"), r"(?m)^([\w-]+@)?github\.com$")

    def test_desvio_na_config_da_copia(self):
        self.pronta()
        self.marcar()
        self.git("config", "url.ssh://git@outro.invalid/.insteadOf", "git@github.com:")
        self.recusado_pelo_origin()

    def test_desvio_no_ambiente_da_sessao(self):
        self.pronta()
        self.marcar()
        self.recusado_pelo_origin(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="url.ssh://git@outro.invalid/.insteadOf",
                                  GIT_CONFIG_VALUE_0="git@github.com:")

    def test_ambiente_que_conserta_o_origin_da_copia_nao_basta(self):
        self.pronta()
        self.marcar()
        self.git("remote", "set-url", "origin", "ssh://git@outro.invalid/rodrigo-isensee/Forge")
        self.recusado_pelo_origin(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="url.ssh://git@github.com/.insteadOf",
                                  GIT_CONFIG_VALUE_0="ssh://git@outro.invalid/")


class Recusas(saida.Promocao):
    def test_endereco_fora_da_forma_diz_arquivo_causa_e_correcao(self):
        self.pronta()
        self.marcar()
        config = self.proj.resolve() / ".git" / "config"
        for url in ("http://github.com/rodrigo-isensee/Forge", "ext::sh -c x", "https://github.com/outro/Forge", str(self.remoto)):
            self.git("remote", "set-url", "origin", url)
            with self.subTest(url=url):
                r = self.hook(saida.PRONTO)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("o origin desta cópia não é o repositório do Forge", r.stderr)
                self.assertIn("Corrigir: git remote set-url origin https://github.com/rodrigo-isensee/Forge", r.stderr)
                self.assertIn(f"(arquivo: {config})", r.stderr)
                self.assertNotIn(url, r.stderr.replace(str(config), ""))  # o endereço pode ter credencial
        self.assertEqual(self.gh_chamadas(), [])

    def recusado(self, **falso):
        erro = io.StringIO()
        with mock.patch.object(parecer, "git", **falso) as git, contextlib.redirect_stderr(erro), \
                self.assertRaises(SystemExit) as fim:
            parecer.git_na_promocao(AQUI, "o remoto", "ls-remote", "origin")
        self.assertEqual(fim.exception.code, 2)
        return git, erro.getvalue()

    def test_leitura_sem_resposta_ou_com_erro_recusa(self):
        for erro in (subprocess.SubprocessError("x"), OSError("x"), ValueError("x")):
            with self.subTest(erro=erro):
                self.assertIn(f"não li o remoto ({type(erro).__name__})", self.recusado(side_effect=erro)[1])
        git, texto = self.recusado(return_value=(128, ""))
        self.assertIn("não li o remoto: o git ls-remote saiu com 128", texto)
        ambiente = dict(git.call_args.kwargs["ambiente"])
        self.assertFalse(Path(ambiente.pop("GIT_TRACE2_EVENT")).parent.exists())  # a pasta do registro sumiu
        self.assertEqual(ambiente, {**parecer.SEM_SUBSTITUICAO, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"})

    def test_prazo_vencido_diz_o_limite(self):
        texto = self.recusado(side_effect=subprocess.TimeoutExpired(["git", "https://u:segredo@exemplo.invalid"], 5))[1]
        self.assertIn("não li o remoto: prazo vencido, sem resposta do git em 5 s. Corrigir: confira a rede e tente de novo", texto)
        self.assertNotIn("exemplo.invalid", texto)

    def test_erro_do_git_diz_se_falta_credencial(self):
        endereco = "'https://u@exemplo.invalid'"
        for erro, causa in ((f"could not read Username for {endereco}: terminal prompts disabled", "falta a credencial"),
                            (f"could not read Password for {endereco}: terminal prompts disabled", "falta a credencial"),
                            (f"Authentication failed for {endereco}", "falta a credencial"),
                            (f"unable to access {endereco}: Could not resolve host", "o git ls-remote saiu com 128")):
            def falha(*_, ambiente, erro=erro):
                Path(ambiente["GIT_TRACE2_EVENT"]).write_text(json.dumps({"event": "error", "msg": erro}), encoding="utf-8")
                return 128, ""
            with self.subTest(erro=erro):
                texto = self.recusado(side_effect=falha)[1]
                self.assertIn(f"não li o remoto: {causa}", texto)
                self.assertIn("tente de novo", texto)  # o caminho de volta cabe na mensagem
                self.assertNotIn("exemplo.invalid", texto)

    def test_leitura_que_deu_certo_depois_de_um_erro_registrado_vale(self):
        def certo(*_, ambiente):
            Path(ambiente["GIT_TRACE2_EVENT"]).write_text("Authentication failed for 'x'", encoding="utf-8")
            return 0, "lido"
        with mock.patch.object(parecer, "git", side_effect=certo):
            self.assertEqual(parecer.git_na_promocao(AQUI, "o remoto", "ls-remote", "origin"), "lido")

    def test_programa_da_promocao_nao_recebe_git_herdado(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": "/nao-existe"}):
            lido = parecer.rodar_na_promocao(AQUI, [sys.executable, "-I", "-c", "import os; print(os.environ.get('GIT_DIR'))"],
                                             "o teste", timeout=30)
        self.assertEqual(lido.strip(), "None")


if __name__ == "__main__":
    unittest.main()
