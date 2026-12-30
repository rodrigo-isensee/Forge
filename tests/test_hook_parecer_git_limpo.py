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


class EnderecoLido(saida.Promocao):
    """O endereço conferido é o que a leitura do remoto usa. O `ssh` falso responde por qualquer host: sem a recusa, passaria."""
    FORA = "o origin desta cópia não é o repositório do Forge"

    def recusado_pelo_origin(self, **ambiente):
        r = self.hook(saida.PRONTO, **ambiente)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(self.FORA, r.stderr)
        self.assertNotIn("outro.invalid", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_forma_que_o_git_le_de_outro_jeito(self):
        self.pronta()
        self.marcar()
        repo = "github.com/rodrigo-isensee/Forge"
        subprocess.run(["git", "clone", "-q", "--mirror", str(self.remoto), str(self.proj / f"git@{repo}")], check=True, env=self.env)
        for url in (f"https://outro.invalid#@{repo}", f"https://outro.invalid?@{repo}", f"ssh://outro.invalid#@{repo}",
                    f"ssh://outro.invalid?@{repo}", "outro.invalid#@github.com:rodrigo-isensee/Forge",
                    f"git@{repo}"):  # a última, sem o `:`, é uma pasta para o git
            self.git("config", "remote.origin.url", url)
            with self.subTest(url=url):
                self.recusado_pelo_origin()

    def test_formas_legitimas_seguem_aceitas(self):
        remoto = parecer.forge_check().modulo_do_bin("forge_pareceres").REMOTO
        for base in ("https://github.com/", "https://usuario@github.com/", "https://usuario:senha@github.com/", "ssh://github.com/",
                     "ssh://git@github.com/", "git@github.com:"):
            for fim in ("", ".git", "/", ".git/"):
                with self.subTest(base=base, fim=fim):
                    self.assertEqual(remoto.fullmatch(f"{base}dono/repo{fim}").groups(), ("github.com", "dono", "repo"))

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
