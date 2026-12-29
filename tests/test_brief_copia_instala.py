"""v049 E1.3988 (COPIA-LEVE-DISCO, corte K5): o brief gerado manda criar a cópia com `--instalar` (as dependências vêm pelo
forge-copia, nunca instaladas nem copiadas à mão), e a opção não quebra a cópia do próprio Forge, que não tem o que instalar."""
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_copia import Base, BriefComum  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FRASE = "as dependências vêm pelo --instalar: nunca as instale nem as copie à mão"
SAIDA = "a sua cópia sai só pelo `forge-copia limpar`, nunca por `rm`, que no sandbox deixa a pasta com o arquivo protegido"


def linha_da_copia(saida):
    (linha,) = [l for l in saida.splitlines() if l.startswith("- cópia só sua")]
    return linha


def comando_da_copia(linha):
    (comando,) = re.findall(r"`(forge-copia clone [^`]*)`", linha)
    return comando


class BriefMandaInstalar(BriefComum, unittest.TestCase):
    def test_a_copia_nova_do_codigo_traz_instalar_e_a_frase(self):
        saida, rc, erros = self.gerar()
        self.assertEqual(rc, 0, erros)
        linha = linha_da_copia(saida)
        self.assertTrue(comando_da_copia(linha).endswith(" --papel dev-exemplo --instalar"), linha)
        self.assertIn(f"; {FRASE}; nunca a cópia de outro agente", linha)

    def test_a_copia_nova_do_parecer_traz_instalar_e_a_frase(self):
        for etapa in ("review", "seguranca", "qa"):
            with self.subTest(etapa):
                saida, rc, erros = self.gerar(etapa=etapa)
                self.assertEqual(rc, 0, erros)
                linha = linha_da_copia(saida)
                self.assertTrue(comando_da_copia(linha).endswith(" --papel dev-exemplo --revisao --instalar"), linha)
                self.assertIn(f"; {FRASE}; nunca a cópia de outro agente", linha)


class BriefDizComoACopiaSai(BriefComum, unittest.TestCase):
    """v049 E1.4193 (COPIA-LEVE-DISCO, corte 6): nas quatro formas da linha, a cópia sai pelo `forge-copia limpar`; e, no brief
    inteiro, `rm` só aparece nessa proibição."""

    def confere(self, saida):
        self.assertEqual(linha_da_copia(saida).count(SAIDA), 1, saida)
        self.assertNotRegex(saida.replace(SAIDA, ""), r"\brm\b")

    def test_copia_nova_do_codigo(self):
        saida, rc, erros = self.gerar()
        self.assertEqual(rc, 0, erros)
        self.confere(saida)

    def test_copia_nova_do_parecer(self):
        for etapa in ("review", "seguranca", "qa"):
            with self.subTest(etapa):
                saida, rc, erros = self.gerar(etapa=etapa)
                self.assertEqual(rc, 0, erros)
                self.confere(saida)

    def test_copia_ja_criada(self):
        with mock.patch.object(self.fc, "copia_ja_criada", return_value=True):
            saida, rc, erros = self.gerar()
        self.assertEqual(rc, 0, erros)
        self.assertIn("(já criada)", linha_da_copia(saida))
        self.confere(saida)

    def test_copia_do_repositorio_de_codigo_a_parte(self):
        for parecer in (None, ("melhoria/x-parecer", "a" * 40)):
            with self.subTest(parecer=parecer):
                linha = self.fc.linha_da_copia_local("/codigo", "/copia", "melhoria/x", "develop", parecer)
                self.assertIn("worktree add", linha)
                self.confere(linha)


class CopiaDoForgeComInstalar(Base):
    """A origem tem os mesmos caminhos versionados do Forge (arquivos vazios): é pelos caminhos que o forge-copia acha o lockfile."""

    def test_instalar_so_avisa_que_nao_ha_o_que_instalar(self):
        nomes = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split("\0")[:-1]
        self.assertIn("bin/forge-copia", nomes)
        for nome in nomes:
            arquivo = self.origem / nome
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            arquivo.touch()
        self.git(self.origem, "add", "-A", "-f")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "arvore do Forge")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        destino = self.pasta / "do-forge"
        r = self.copia("clone", str(destino), "--branch", "melhoria/x", "--origem", str(self.origem), "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nenhuma stack detectada na cópia", r.stderr)
        self.assertTrue((destino / "bin" / "forge-copia").is_file())


if __name__ == "__main__":
    unittest.main()
