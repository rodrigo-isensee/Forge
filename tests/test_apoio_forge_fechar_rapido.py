"""Teste do apoio de velocidade do forge-fechar (`tests/apoio_forge_fechar_rapido.py`): o modelo copiado e o bash direto."""
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import apoio_forge_fechar_rapido as apoio  # noqa: E402
import test_fechar_automatico as auto  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402


class BashDireto(unittest.TestCase):
    def test_so_a_primeira_linha_env_bash_muda(self):
        corpo = 'echo "$1"\n#!/usr/bin/env bash\n'
        self.assertEqual(apoio.bash_direto(apoio.ENV_BASH + corpo), f"#!{apoio.BASH}\n" + corpo)
        self.assertTrue(os.path.isabs(apoio.BASH))

    def test_outro_texto_volta_igual(self):
        for texto in ("#!/bin/sh\necho\n", "echo\n" + apoio.ENV_BASH, ""):
            with self.subTest(texto=texto):
                self.assertEqual(apoio.bash_direto(texto), texto)


class CopiarModelo(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(prefix="apoio-fechar-")
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        modelos = mock.patch.dict(apoio._modelos, clear=True)  # cada teste monta os seus, sem os de outro
        modelos.start()
        self.addCleanup(modelos.stop)
        self.montagens = 0
        self.env = sem_manutencao(dict({k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, HOME=str(self.raiz),
                                       GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@exemplo.test",
                                       GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@exemplo.test"))

    def falso(self, nome):
        """O que o `copiar_modelo` lê de um teste: tmp, remoto, proj e env."""
        t = types.SimpleNamespace(tmp=self.raiz / nome, env=self.env)
        t.tmp.mkdir()
        t.remoto, t.proj = t.tmp / "remoto.git", t.tmp / "proj"
        return t

    def git(self, pasta, *args):
        return subprocess.run(["git", "-C", str(pasta), *args], env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def montar(self, t):
        self.montagens += 1
        t.remoto.parent.mkdir(exist_ok=True)
        self.git(self.raiz, "init", "-q", "--bare", str(t.remoto))
        remoto_sem_manutencao(t.remoto)
        self.git(self.raiz, "clone", "-q", str(t.remoto), str(t.proj))
        (t.proj / "a").write_text("1\n")
        self.git(t.proj, "add", "a")
        self.git(t.proj, "commit", "-q", "-m", "c")
        self.git(t.proj, "push", "-q", "origin", "HEAD:refs/heads/develop")

    def test_monta_uma_vez_e_cada_copia_tem_o_seu_remoto(self):
        um, dois = self.falso("um"), self.falso("dois")
        apoio.copiar_modelo("k", um, self.montar)
        apoio.copiar_modelo("k", dois, self.montar)
        self.assertEqual(self.montagens, 1)
        for t in (um, dois):
            self.assertEqual((t.remoto, t.proj), (t.tmp / "remoto.git", t.tmp / "proj"))
            self.assertEqual(self.git(t.proj, "config", "remote.origin.url"), str(t.remoto))

    def test_o_que_um_teste_muda_nao_chega_ao_outro(self):
        um = self.falso("um")
        apoio.copiar_modelo("k", um, self.montar)
        antes = self.git(um.remoto, "rev-parse", "develop")
        (um.proj / "a").write_text("2\n")
        self.git(um.proj, "commit", "-q", "-am", "muda")
        self.git(um.proj, "push", "-q", "origin", "HEAD:refs/heads/develop")
        dois = self.falso("dois")
        apoio.copiar_modelo("k", dois, self.montar)
        self.assertEqual((dois.proj / "a").read_text(), "1\n")
        self.assertEqual(self.git(dois.remoto, "rev-parse", "develop"), antes)

    def test_copia_sai_com_o_indice_relido(self):
        um = self.falso("um")
        apoio.copiar_modelo("k", um, self.montar)
        self.assertEqual(self.git(um.proj, "diff-files", "--name-only"), "")

    def test_o_que_havia_no_destino_sai(self):
        um = self.falso("um")
        um.proj.mkdir()
        (um.proj / "sobra").write_text("x\n")
        apoio.copiar_modelo("k", um, self.montar)
        self.assertFalse((um.proj / "sobra").exists())

    def test_chaves_diferentes_tem_modelos_diferentes(self):
        apoio.copiar_modelo("k", self.falso("um"), self.montar)
        apoio.copiar_modelo("outra", self.falso("dois"), self.montar)
        self.assertEqual(self.montagens, 2)

    def test_ambiente_trocado_monta_outro_modelo_no_formato_pedido(self):
        um = self.falso("um")
        apoio.copiar_modelo("k", um, self.montar)
        self.env = sem_manutencao(dict(self.env, GIT_DEFAULT_HASH="sha256"))
        dois = self.falso("dois")
        apoio.copiar_modelo("k", dois, self.montar)
        self.assertEqual(self.montagens, 2)
        self.assertEqual([self.git(t.proj, "rev-parse", "--show-object-format") for t in (um, dois)], ["sha1", "sha256"])

    def test_pasta_do_teste_no_ambiente_nao_monta_outro_modelo(self):
        for nome in ("um", "dois"):
            t = self.falso(nome)
            t.env = sem_manutencao(dict(self.env, ESTADO=str(t.tmp / "estado")))
            apoio.copiar_modelo("k", t, self.montar)
        self.assertEqual(self.montagens, 1)

    def test_config_global_e_git_do_teste_entram_pelo_conteudo(self):
        """O arquivo fica no mesmo lugar dentro da pasta de cada teste: só o texto dele diz que o repositório seria outro."""
        def montar_de(nome, config, git):
            t = self.falso(nome)
            (t.tmp / "bin").mkdir()
            (t.tmp / "gitconfig").write_text(config, encoding="utf-8")
            (t.tmp / "bin" / "git").write_text(git, encoding="utf-8")
            (t.tmp / "bin" / "git").chmod(0o755)
            t.env = sem_manutencao(dict(self.env, GIT_CONFIG_GLOBAL=str(t.tmp / "gitconfig"), PATH=f"{t.tmp / 'bin'}:{os.environ['PATH']}"))
            apoio.copiar_modelo("k", t, self.montar)
            return self.montagens

        falso = f'#!/bin/sh\nexec "{shutil.which("git")}" "$@"\n'
        self.assertEqual(montar_de("um", "", falso), 1)
        self.assertEqual(montar_de("igual", "", falso), 1)
        self.assertEqual(montar_de("config", "[core]\n\tautocrlf = false\n", falso), 2)
        self.assertEqual(montar_de("git", "", falso + "# outro\n"), 3)

    def test_config_global_que_nao_existe_nao_quebra_o_retrato(self):
        um = self.falso("um")
        um.env = sem_manutencao(dict(self.env, GIT_CONFIG_GLOBAL=str(um.tmp / "nao-existe")))
        apoio.copiar_modelo("k", um, self.montar)
        self.assertEqual(self.montagens, 1)

    def test_metodo_git_trocado_monta_outro_modelo(self):
        um, dois, tres = self.falso("um"), self.falso("dois"), self.falso("tres")
        um.git = dois.git = self.git
        tres.git = lambda *a: None
        for t in (um, dois, tres):
            apoio.copiar_modelo("k", t, self.montar)
        self.assertEqual(self.montagens, 2)

    def test_outra_montagem_na_mesma_chave_monta_outro_modelo(self):
        def com_mais_um_arquivo(t):
            self.montar(t)
            (t.proj / "extra").write_text("x\n")

        apoio.copiar_modelo("k", self.falso("um"), self.montar)
        dois = self.falso("dois")
        apoio.copiar_modelo("k", dois, com_mais_um_arquivo)
        self.assertTrue((dois.proj / "extra").exists())

    def test_pareceres_trocados_pela_subclasse_montam_outro_modelo(self):
        class SemQa(auto.Automatico):
            def pareceres(self, nome="x", **por_tipo):
                super().pareceres(nome, qa=None, **por_tipo)

        tem = []
        for classe in (auto.Automatico, SemQa):
            t = classe("test_rascunho_para")
            self.addCleanup(t.doCleanups)
            t.setUp()
            tem.append(subprocess.run(["git", "-C", str(t.proj), "cat-file", "-e", "melhoria/x:docs/qa/x.md"], env=sem_manutencao(t.env),
                                      capture_output=True).returncode == 0)
        self.assertEqual(tem, [True, False])

    def test_montagem_que_falha_nao_fica_guardada_e_devolve_os_caminhos(self):
        um = self.falso("um")

        def quebra(_):
            raise RuntimeError("quebrou")

        with self.assertRaises(RuntimeError):
            apoio.copiar_modelo("k", um, quebra)
        self.assertEqual((um.remoto, um.proj), (um.tmp / "remoto.git", um.tmp / "proj"))
        apoio.copiar_modelo("k", um, self.montar)
        self.assertEqual(self.montagens, 1)

    def test_modelo_sem_o_remoto_dele_no_config_falha(self):
        def sem_remoto(t):
            self.montar(t)
            self.git(t.proj, "remote", "set-url", "origin", "/outro/remoto.git")

        with self.assertRaisesRegex(AssertionError, "não tem o remoto dele"):
            apoio.copiar_modelo("k", self.falso("um"), sem_remoto)


if __name__ == "__main__":
    unittest.main()
