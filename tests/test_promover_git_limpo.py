"""E900.955: `scripts/promover-homolog.py` lê o repositório pelo mesmo git das outras ferramentas (o `git()` do bin/forge-check).

Repositório temporário com remoto local e `gh` falso, os do test_promover_homolog. Sem rede.
"""
import importlib.util
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_promover_homolog as promo  # noqa: E402  (o módulo: o repositório de brinquedo, sem herdar os testes dele)

CHAVES_DE_PARCIAL = (("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
                     ("extensions.partialClone", "origin"))


def carregar():
    spec = importlib.util.spec_from_file_location("promover_homolog", promo.SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class MesmoGit(promo.Promover):
    """A promoção usa a rede do usuário e só os objetos que a cópia já tem."""

    def setUp(self):
        super().setUp()
        self.pronta()
        self.marca = self.tmp / "marca"

    def programa(self, resto):
        arquivo = self.tmp / "programa.sh"
        arquivo.write_text(f'#!/bin/sh\ntouch "{self.marca}"\n{resto}\n', encoding="utf-8")
        arquivo.chmod(0o755)
        return str(arquivo)

    def test_busca_usa_a_rede_do_usuario_com_a_mesma_saida(self):
        self.roda()  # abre o PR falso: as duas rodadas comparadas o reusam
        antes = self.roda()
        self.assertEqual(antes.returncode, 0, antes.stdout + antes.stderr)
        self.git("config", "remote.origin.uploadpack", self.programa('exec git-upload-pack "$@"'))
        self.git("fetch", "-q", "origin")
        self.assertTrue(self.marca.exists(), "o caso não exercita a configuração da cópia")
        self.marca.unlink()
        depois = self.roda()
        self.assertEqual((depois.returncode, depois.stdout, depois.stderr), (0, antes.stdout, antes.stderr))
        self.assertFalse(self.marca.exists())

    def test_leitura_em_texto_e_crua(self):
        (self.proj / "x.txt").write_bytes(b"\na\r\nb\rc \xff\n")
        (self.proj / "y.txt").write_bytes(b"\na\r\nb\rc \n")
        self.git("-c", "core.autocrlf=false", "add", "x.txt", "y.txt")
        self.git("commit", "-q", "-m", "test: fim de linha")
        mod = carregar()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.proj)
        self.assertEqual(mod.git("show", "HEAD:x.txt", cru=True).stdout, "\na\r\nb\rc \ufffd\n")
        self.assertEqual(mod.git("show", "HEAD:y.txt").stdout, "\na\nb\nc \n")
        with self.assertRaises(UnicodeDecodeError):
            mod.git("show", "HEAD:x.txt")

    def test_busca_que_falha_para_com_o_comando_e_a_correcao(self):
        self.git("remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("git fetch origin saiu com 128; confira a rede", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_copia_parcial_e_recusada_sem_buscar_objeto(self):
        self.git("config", "uploadpack.allowFilter", "true", cwd=self.remoto)
        parcial = self.tmp / "parcial"
        self.git("clone", "-q", "--filter=blob:none", "--no-checkout", "-b", "develop", f"file://{self.remoto}", str(parcial),
                 cwd=self.tmp)
        self.proj = parcial
        self.escrever(".claude-plugin/plugin.json", '{"name": "forge"}')
        self.git("config", "remote.origin.uploadpack", self.programa('exec git-upload-pack "$@"'))
        for args in ((), ("--dry-run",), ("--conferir-ref", self.git("rev-parse", "HEAD"))):
            with self.subTest(args=args):
                self.assert_parcial(self.roda(*args))
                self.assertFalse(self.marca.exists())
        self.git("show", "HEAD:CHANGELOG.md")
        self.assertTrue(self.marca.exists(), "o caso não exercita o objeto que falta")

    def assert_parcial(self, r):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("esta cópia é parcial", r.stderr)
        self.assertIn("rode numa cópia completa (git clone sem --filter)", r.stderr)

    def test_cada_chave_de_copia_parcial_basta(self):
        config = self.proj / ".git" / "config"
        original = config.read_bytes()
        for chave, valor in CHAVES_DE_PARCIAL:
            with self.subTest(chave=chave):
                self.git("config", chave, valor)
                self.assert_parcial(self.roda("--dry-run"))
                config.write_bytes(original)
        with self.subTest(chave="nome de remoto fora do UTF-8"):
            config.write_bytes(original + b'[remote "\xff"]\n\tpromisor = true\n')
            self.assert_parcial(self.roda("--dry-run"))


class GitQueNaoRoda(unittest.TestCase):
    """Sem o git das outras ferramentas, a promoção para; nunca recua para outro."""

    def setUp(self):
        self.mod = carregar()

    def para(self):
        with redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            self.mod.git("rev-parse", "HEAD")
        self.assertEqual(saida.exception.code, 1)
        return erro.getvalue()

    def test_forge_check_ausente_para(self):
        with mock.patch.object(self.mod, "FORGE_CHECK", Path(os.devnull) / "forge-check"):
            self.assertIn("git rev-parse HEAD não rodou", self.para())

    def test_acima_do_limite_para_com_o_limite_da_promocao(self):
        self.assertEqual(self.mod.forge_check().GIT_TIMEOUT_S, 120)
        with mock.patch.object(self.mod.forge_check(), "git", side_effect=subprocess.TimeoutExpired("git", 120)):
            self.assertIn("git rev-parse HEAD passou de 120 s", self.para())


if __name__ == "__main__":
    unittest.main()
