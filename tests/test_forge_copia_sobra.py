"""bin/forge-copia clone --instalar: a sobra de uma instalação interrompida (o `<pasta>.novo`) sai só de dentro da própria cópia (v052 E900.906).

A pasta das dependências que virou link, ou que mudou de lugar, antes ou depois da conferência, não leva a remoção para fora: o que não se
confere fica, e a cópia instala a própria. A sobra legítima sai, também com nome fora do comum. Só pastas temporárias, sem rede."""
import io
import os
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as tfc  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_deps as deps  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

MOD = carregar("forge_copia_sobra", tfc.BIN)
NOMES = ("com espaço", "a[b]*?", "-rf", ":(top)x", "linha\nnova", os.fsdecode(b"n\xff"))


def com_sobra(pasta):
    """Põe em `pasta` um dm.novo com um arquivo, e devolve o arquivo."""
    (pasta / "dm.novo").mkdir(parents=True)
    (pasta / "dm.novo" / "f").write_text("x")
    return pasta / "dm.novo" / "f"


def trocar(pasta, fora):
    """A pasta sai do nome (fica ao lado, com .x) e o nome vira link para `fora`."""
    os.rename(pasta, f"{pasta}.x")
    os.symlink(fora, pasta)


class Funcao(tfc.Base):
    def armar(self, sub="web"):
        """(cópia, a pasta das dependências com a sobra, o arquivo de mesmo nome fora da cópia)."""
        d = self.pasta / "wt" / "c"
        self.git(self.pasta, "init", "-q", str(d))
        com_sobra(d / sub)
        return d, d / sub, com_sobra(self.fora / "alvo")

    def sem_sobra(self, d, pasta):
        with mock.patch.dict(os.environ, self.env, clear=True):
            return MOD.sem_sobra(str(d), str(pasta / "dm.novo"))

    def test_sobra_legitima_sai_com_qualquer_nome_e_a_versionada_fica(self):
        for nome in ("web", *NOMES):
            with self.subTest(nome=ascii(nome)):
                d, pasta, _ = self.armar(nome)
                self.assertTrue(self.sem_sobra(d, pasta))
                self.assertFalse(os.path.lexists(pasta / "dm.novo"))
                com_sobra(pasta)
                self.git(d, "add", "-A")
                self.assertFalse(self.sem_sobra(d, pasta))
                self.assertTrue((pasta / "dm.novo" / "f").exists(), "apagou a versionada")
            shutil.rmtree(d)
            shutil.rmtree(self.fora / "alvo")

    def test_pasta_trocada_por_link_antes_da_conferencia(self):
        d, pasta, alvo = self.armar()
        trocar(pasta, alvo.parent.parent)
        self.assertFalse(self.sem_sobra(d, pasta))
        self.assertTrue(alvo.exists(), "apagou fora da cópia")

    def test_pasta_trocada_por_link_depois_da_conferencia_do_git(self):
        d, pasta, alvo = self.armar()
        original = MOD.ler

        def ler(*a, **k):
            lido = original(*a, **k)
            trocar(pasta, alvo.parent.parent)
            return lido
        with mock.patch.object(MOD, "ler", ler):
            self.assertFalse(self.sem_sobra(d, pasta))
        self.assertTrue(alvo.exists(), "apagou fora da cópia")

    def test_pasta_trocada_por_link_depois_da_conferencia_do_lugar(self):
        d, pasta, alvo = self.armar()
        original = os.readlink

        def readlink(*a, **k):
            lido = original(*a, **k)
            if not os.path.islink(pasta):
                trocar(pasta, alvo.parent.parent)
            return lido
        with mock.patch.object(MOD.os, "readlink", readlink):
            self.sem_sobra(d, pasta)
        self.assertTrue(os.path.islink(pasta), "a troca não aconteceu na janela")
        self.assertTrue(alvo.exists(), "apagou fora da cópia")

    def test_link_no_meio_do_caminho(self):
        d, pasta, _ = self.armar("a/web")
        alvo = com_sobra(self.fora / "meio" / "web")
        trocar(d / "a", self.fora / "meio")
        self.assertFalse(self.sem_sobra(d, pasta))
        self.assertTrue(alvo.exists(), "apagou fora da cópia")

    def test_sobra_que_e_link_fica_e_o_alvo_tambem(self):
        d, pasta, alvo = self.armar()
        shutil.rmtree(pasta / "dm.novo")
        os.symlink(alvo.parent, pasta / "dm.novo")
        self.assertFalse(self.sem_sobra(d, pasta))
        self.assertTrue(os.path.islink(pasta / "dm.novo"))
        self.assertTrue(alvo.exists(), "apagou pelo link")

    def test_clone_que_falha_com_a_pasta_trocada_nao_apaga_fora(self):
        d, pasta, alvo = self.armar()
        shutil.rmtree(pasta / "dm.novo")
        (self.fora / "ancora").write_text("{}")
        original = subprocess.run

        def run(cmd, *a, **k):
            if cmd[0] != "cp":
                return original(cmd, *a, **k)
            trocar(pasta, alvo.parent.parent)
            return subprocess.CompletedProcess(cmd, 1)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(MOD.subprocess, "run", run):
            motivo = MOD.pelo_novo(str(d), str(pasta), "dm", str(self.fora), str(self.fora / "ancora"))
        self.assertIn("o clone de blocos falhou (rc=1", motivo)
        self.assertTrue(alvo.exists(), "apagou fora da cópia")


class PontaAPonta(tfc.Base):
    """O comando inteiro: a pasta vira link enquanto o --instalar lê a versão do runtime, entre achar o lockfile e tirar a sobra."""
    pacote = tfc.Instalar.pacote
    roda = tfc.Instalar.roda
    arquivos = tfc.Subpasta.arquivos
    escreve = deps.Modelo.escreve
    modelo = deps.Modelo.modelo

    def test_instalar_com_a_pasta_trocada_no_meio_nao_apaga_fora(self):
        deps.Modelo.preparar(self)
        self.git(self.origem, "rm", "-q", "marca.lock")
        self.escreve("web/marca.lock", "x\n")
        arma = self.fora / "arma"
        versao = f'if [ -e "{arma}" ]; then mv "$PWD" "$PWD.x"; ln -s "{self.fora / "alvo"}" "$PWD"; fi; echo v20.11.1'
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**deps.SPEC, "modelo": {**deps.SPEC["modelo"], "versao": ["sh", "-c", versao]}})
        r = self.roda(self.wt / "p0", "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.modelo(deps.CHAVE.search(r.stderr).group(1))
        arma.touch()
        alvo, d = com_sobra(self.fora / "alvo"), self.wt / "p1"
        r = self.roda(d, "--instalar")
        self.assertTrue((d / "web").is_symlink(), r.stderr)
        self.assertTrue(alvo.exists(), "apagou fora da cópia: " + r.stderr)
        self.assertIn("ou o .novo já existe na cópia; instalo a própria", r.stderr)


if __name__ == "__main__":
    unittest.main()
