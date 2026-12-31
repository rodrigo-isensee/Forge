"""Teste do apoio de velocidade do forge-fechar (`tests/apoio_forge_fechar_rapido.py`): o modelo copiado e o bash direto."""
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import apoio_forge_fechar_rapido as apoio  # noqa: E402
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
