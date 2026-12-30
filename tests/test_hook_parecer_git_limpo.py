"""E900.954: o hook `parecer` lê o remoto pelo mesmo git das outras ferramentas (o `git()` do bin/forge-check). Sem rede: remoto
local atrás de um `ssh` falso, `gh` falso e, no https, um proxy local fechado."""
import ast
import contextlib
import io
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
        self.assertIn("não li o remoto: o git ls-remote saiu com 128", r.stderr)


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
        for erro in (subprocess.TimeoutExpired("git", 5), OSError("x"), ValueError("x")):
            with self.subTest(erro=erro):
                self.assertIn(f"não li o remoto ({type(erro).__name__})", self.recusado(side_effect=erro)[1])
        git, texto = self.recusado(return_value=(128, ""))
        self.assertIn("não li o remoto: o git ls-remote saiu com 128", texto)
        self.assertEqual(git.call_args.kwargs["ambiente"], {**parecer.SEM_SUBSTITUICAO, "GIT_TERMINAL_PROMPT": "0"})

    def test_programa_da_promocao_nao_recebe_git_herdado(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": "/nao-existe"}):
            lido = parecer.rodar_na_promocao(AQUI, [sys.executable, "-I", "-c", "import os; print(os.environ.get('GIT_DIR'))"],
                                             "o teste", timeout=30)
        self.assertEqual(lido.strip(), "None")


if __name__ == "__main__":
    unittest.main()
