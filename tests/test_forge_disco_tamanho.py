"""bin/forge_disco.py (COPIA-LEVE-DISCO, v049 E1.2266): `tamanho_da_copia(caminho)` devolve os bytes que a cópia ocupa de
fato (blocos alocados, como o `du`): não segue atalho, conta cada inode uma vez, deixa fora os objetos emprestados por
alternates e dá erro com o caminho, nunca 0 em silêncio. A meta (D0 de 14/12, E1.2274) compara isso com a árvore de
trabalho: `cabe_na_meta` aceita até a árvore mais `FOLGA_COPIA_MB`, que mora só ali.

Os 6 ataques do rascunho (staging/coach-2261/1-copia-medida-tamanho-tech-lead.md), um por classe. O `git` e o `du` rodam
com ambiente limpo (AR-4), sem shell; o `git` pelo ponto único `sem_manutencao`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "bin"))
import forge_disco  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

BLOCO = 4096
MIB = 1024 * 1024


def escrever(caminho, n):
    """Arquivo com n bytes de conteúdo que não comprime nem fica esparso."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(os.urandom(n))


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        self.copia = self.tmp / "copia"
        escrever(self.copia / "a.txt", 10_000)
        escrever(self.copia / "sub" / "b.txt", 20_000)

    def medir(self):
        return forge_disco.tamanho_da_copia(self.copia)


class Meta(unittest.TestCase):
    """D0 de 14/12: a cópia nova cabe na árvore de trabalho mais até 10 MB; a meta é relativa, sem teto fixo."""
    def test_folga_e_10_mb_acima_da_arvore_e_o_teto_fixo_saiu(self):
        self.assertEqual(forge_disco.FOLGA_COPIA_MB, 10)
        self.assertFalse(hasattr(forge_disco, "LIMITE_COPIA_MB"))

    def test_cabe_ate_a_arvore_mais_a_folga_e_nem_um_byte_a_mais(self):
        arvore = 91 * MIB
        self.assertTrue(forge_disco.cabe_na_meta(arvore + 10 * MIB, arvore))
        self.assertFalse(forge_disco.cabe_na_meta(arvore + 10 * MIB + 1, arvore))

    def test_arvore_acima_de_50_mb_ainda_cabe(self):
        self.assertTrue(forge_disco.cabe_na_meta(79 * MIB + 5 * MIB, 79 * MIB))


class Atalhos(Base):
    """Ataque 1: atalho para pasta enorme, para fora e para o pai; nada é seguido e a conta termina."""
    def test_atalho_para_pasta_enorme_e_para_o_pai_nao_entra_na_conta(self):
        enorme = self.tmp / "enorme"
        escrever(enorme / "grande.bin", MIB)
        antes = self.medir()
        (self.copia / "para-fora").symlink_to(enorme, target_is_directory=True)
        (self.copia / "sub" / "laco").symlink_to(self.copia, target_is_directory=True)
        (self.copia / "arquivo-de-fora").symlink_to(enorme / "grande.bin")
        depois = self.medir()
        self.assertGreater(antes, 30_000)
        self.assertLess(depois - antes, BLOCO * 3, (antes, depois))


class Hardlinks(Base):
    """Ataque 2: o mesmo inode em 2 caminhos conta 1 vez."""
    def test_hardlink_conta_uma_vez(self):
        escrever(self.copia / "c.bin", 256 * 1024)
        antes = self.medir()
        os.link(self.copia / "c.bin", self.copia / "sub" / "c-de-novo.bin")
        self.assertLess(self.medir() - antes, BLOCO)


class Erros(Base):
    """Ataque 3: dado ausente não vira zero; o erro traz o caminho."""
    def test_caminho_inexistente_da_erro_com_o_caminho(self):
        falta = self.tmp / "nao-existe"
        with self.assertRaises(FileNotFoundError) as e:
            forge_disco.tamanho_da_copia(falta)
        self.assertEqual(e.exception.filename, str(falta))

    def test_arquivo_no_lugar_de_pasta_da_erro_com_o_caminho(self):
        arquivo = self.copia / "a.txt"
        with self.assertRaises(NotADirectoryError) as e:
            forge_disco.tamanho_da_copia(arquivo)
        self.assertEqual(e.exception.filename, str(arquivo))

    def test_permissao_negada_em_subpasta_da_erro_com_o_caminho(self):
        sub = str(self.copia / "sub")
        real = os.scandir

        def negar(pasta):
            if os.fspath(pasta) == sub:
                raise PermissionError(13, "Permission denied", sub)
            return real(pasta)

        with mock.patch.object(forge_disco.os, "scandir", negar), self.assertRaises(PermissionError) as e:
            self.medir()
        self.assertEqual(e.exception.filename, sub)

    def test_copia_que_some_depois_de_medida_a_raiz_da_erro(self):
        def sumiu(pasta):
            raise FileNotFoundError(2, "No such file or directory", os.fspath(pasta))

        with mock.patch.object(forge_disco.os, "scandir", sumiu), self.assertRaises(FileNotFoundError):
            self.medir()


class Alternates(unittest.TestCase):
    """Ataque 4: com `objects/info/alternates`, os objetos do principal ficam fora; sem ele, entram."""
    def git(self, *args):
        env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "LANG": "C",
                              "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                              "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        subprocess.run(["git", *args], cwd=self.tmp, env=env, check=True, capture_output=True)

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        escrever(self.tmp / "principal" / "pesado.bin", 512 * 1024)
        self.git("init", "-q", "principal")
        self.git("-C", "principal", "add", "pesado.bin")
        self.git("-C", "principal", "commit", "-q", "-m", "pesado")
        self.git("clone", "-q", "--shared", "--no-checkout", "principal", "emprestada")
        self.git("clone", "-q", "--no-local", "--no-checkout", "principal", "propria")

    def test_objetos_emprestados_ficam_fora_e_os_proprios_entram(self):
        self.assertTrue((self.tmp / "emprestada" / ".git" / "objects" / "info" / "alternates").is_file())
        emprestada = forge_disco.tamanho_da_copia(self.tmp / "emprestada")
        propria = forge_disco.tamanho_da_copia(self.tmp / "propria")
        self.assertGreater(propria - emprestada, 400 * 1024, (propria, emprestada))


class Corrida(Base):
    """Ataque 5: arquivo ou pasta apagados durante a varredura ficam fora, sem quebrar."""
    def apagar_depois_de_listar(self, alvo):
        real = os.scandir

        def listar_e_apagar(pasta):
            with real(pasta) as it:
                entradas = list(it)
            if alvo.is_dir():
                shutil.rmtree(alvo)
            elif alvo.exists():
                alvo.unlink()
            return iter(entradas)

        return mock.patch.object(forge_disco.os, "scandir", listar_e_apagar)

    def test_arquivo_apagado_na_varredura_fica_fora(self):
        with self.apagar_depois_de_listar(self.copia / "a.txt"):
            self.assertGreater(self.medir(), 20_000)

    def test_pasta_apagada_entre_o_stat_e_a_listagem_fica_fora(self):
        sub = str(self.copia / "sub")
        real = os.scandir

        def sumiu(pasta):
            if os.fspath(pasta) == sub:
                raise FileNotFoundError(2, "No such file or directory", sub)
            return real(pasta)

        with mock.patch.object(forge_disco.os, "scandir", sumiu):
            self.assertGreater(self.medir(), 10_000)


class IgualAoDu(Base):
    """Ataque 6: nomes com espaço, acento e quebra de linha; a soma bate com o `du -sk` (±1 bloco), sem shell."""
    def test_nomes_estranhos_somam_como_o_du(self):
        escrever(self.copia / "com espaço" / "ação\nquebra.txt", 70_000)
        escrever(self.copia / "sub" / "tab\tnome é.bin", 33_000)
        os.link(self.copia / "a.txt", self.copia / "com espaço" / "a de novo")
        (self.copia / "atalho").symlink_to(self.copia / "sub", target_is_directory=True)
        du = subprocess.run(["du", "-sk", "--", str(self.copia)], capture_output=True, text=True, check=True,
                            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"})
        kib = int(du.stdout.split("\t", 1)[0])
        self.assertLessEqual(abs(self.medir() - kib * 1024), BLOCO, (self.medir(), kib))


if __name__ == "__main__":
    unittest.main()
