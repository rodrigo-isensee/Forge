"""v052 E900.475: a volta de versão confere cada destino antes de copiar e só grava dentro da pasta `.forge/` do projeto.
Repositório de brinquedo no TMPDIR, o mesmo da volta esparsa."""
import os
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_voltar_versao_esparso as base  # noqa: E402

COBRE = ("bin/forge-voltar-versao",)
RECUSA = "fora da pasta .forge/"


class VoltaComDestinoConferido(unittest.TestCase):
    # só os ajudantes: herdar a classe rodaria de novo os testes da volta esparsa
    ESPERADO = base.VoltaEsparsa.ESPERADO
    setUp = base.VoltaEsparsa.setUp
    atualizar = base.VoltaEsparsa.atualizar
    escrever = base.VoltaEsparsa.escrever
    git = base.VoltaEsparsa.git
    voltar = base.VoltaEsparsa.voltar
    registrados = base.VoltaEsparsa.registrados

    def recomecar(self):
        self.doCleanups()
        self.setUp()

    def atalho(self, nome, alvo):
        """Troca `nome` por um atalho para `alvo` e registra, para o `git status` sair limpo."""
        caminho = self.proj / nome
        if caminho.is_dir() or caminho.exists():
            self.git("rm", "-q", "-r", nome)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(alvo, caminho)
        self.git("add", nome)
        self.git("commit", "-q", "-m", "atalho")

    def retrato(self, pasta):
        """{caminho: bytes} dos arquivos de `pasta`, para provar que nada foi gravado nela."""
        return {str(p.relative_to(pasta)): p.read_bytes() for p in pasta.rglob("*") if p.is_file()}

    def recusou_sem_mudar(self, externa, nome):
        antes, cabeca = self.retrato(externa), self.git("rev-parse", "HEAD")
        codigo, dito, adds = self.voltar()
        self.assertEqual((codigo, adds), (1, []), dito)
        self.assertEqual(self.retrato(externa), antes)
        self.assertEqual(self.git("rev-parse", "HEAD"), cabeca)
        self.assertEqual(self.git("branch", "--format=%(refname:short)"), "develop")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertNotIn("Plugin:", dito)
        self.assertIn("Não mudei nada", dito)
        self.assertIn(RECUSA, dito)
        self.assertIn(f"  - {nome}", dito)
        self.assertIn("peça ajuda ao Jarvis", dito)
        return dito

    def test_pasta_do_destino_fora_da_forge_recusa_sem_mudar_nada(self):
        for onde in ("../alheia", "app", ".forge-outra"):
            with self.subTest(onde=onde):
                self.recomecar()
                alvo = Path(os.path.normpath(self.proj / onde))
                if not alvo.exists():
                    alvo.mkdir()
                    self.escrever(self.proj / ".git" / "info" / "exclude", ".forge-outra/\n")
                self.atalho(".forge/fora", alvo)
                self.recusou_sem_mudar(alvo, ".forge/fora/muda")

    def test_arquivo_de_destino_fora_da_forge_recusa_exista_ou_nao(self):
        for existe in (True, False):
            with self.subTest(existe=existe):
                self.recomecar()
                externa = self.tmp / "alheia"
                externa.mkdir()
                if existe:
                    self.escrever(externa / "local", "alheio\n")
                self.atalho(".forge/local", externa / "local")
                self.recusou_sem_mudar(externa, ".forge/local")

    def test_a_propria_pasta_forge_fora_do_projeto_recusa(self):
        externa = self.tmp / "alheia"
        shutil.copytree(self.proj / ".forge", externa)
        self.atalho(".forge", externa)
        self.recusou_sem_mudar(externa, ".forge/fora/velho")  # o que já existe lá não seria copiado

    def test_nome_recusado_sai_escapado(self):
        externa = self.tmp / "alheia"
        externa.mkdir()
        self.escrever(self.ponto / "forge" / "a\x1bb" / "f", "f\n")
        self.atalho(".forge/a\x1bb", externa)
        dito = self.recusou_sem_mudar(externa, ".forge/a\\u001bb/f")
        self.assertNotIn("\x1b", dito)

    def test_atalho_so_na_develop_recusa_antes_de_copiar(self):
        """A branch atual não tem o atalho: ele só aparece na branch nova, criada da `develop`."""
        externa = self.tmp / "alheia"
        externa.mkdir()
        self.git("switch", "-q", "-c", "outra")
        self.git("switch", "-q", "develop")
        self.atalho(".forge/fora", externa)
        develop = self.git("rev-parse", "develop")
        self.git("switch", "-q", "outra")
        codigo, dito, adds = self.voltar()
        self.assertEqual((codigo, adds), (1, []), dito)
        self.assertEqual(self.retrato(externa), {})
        self.assertEqual(self.git("branch", "--show-current"), "outra")
        self.assertEqual(self.git("branch", "--format=%(refname:short)").split(), ["develop", "outra"])
        self.assertEqual(self.git("rev-parse", "develop"), develop)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn("Não copiei nenhum arquivo", dito)
        self.assertIn("Só o plugin voltou", dito)
        self.assertIn("  - .forge/fora/muda", dito)

    def test_destino_que_e_pasta_recusa_sem_mudar_nada(self):
        """Onde o ponto tem um arquivo e o projeto tem uma pasta, o lugar final da cópia seria outro."""
        for alheio in (True, False):
            with self.subTest(alheio=alheio):
                self.recomecar()
                externa = self.tmp / "alheia"
                externa.mkdir()
                self.escrever(self.ponto / "forge" / "item", "i\n")
                self.escrever(self.proj / ".forge" / "d" / "outro", "o\n")
                self.git("add", ".forge/d/outro")
                self.git("commit", "-q", "-m", "pasta")
                self.atalho(".forge/item", "d")
                if alheio:
                    self.atalho(".forge/d/item", externa / "item")
                else:  # sem atalho para fora: um arquivo só da pessoa, que o git não versiona
                    self.escrever(self.proj / ".git" / "info" / "exclude", ".forge/d/item\n")
                    self.escrever(self.proj / ".forge" / "d" / "item", "so meu\n")
                dentro = self.retrato(self.proj / ".forge")
                self.recusou_sem_mudar(externa, ".forge/item")
                self.assertEqual(self.retrato(self.proj / ".forge"), dentro)

    def test_a_copia_nunca_grava_dentro_de_um_destino_que_e_pasta(self):
        pasta = self.proj / ".forge" / "item"
        pasta.mkdir()
        self.escrever(self.ponto / "forge" / "item", "i\n")
        self.escrever(self.proj / ".forge" / "item" / "outro", "o\n")
        self.git("add", ".forge/item/outro")
        self.git("commit", "-q", "-m", "pasta")
        modulo = base.carregar()
        plano = ([(self.ponto / "forge" / "item", pasta, ".forge/item")], [], set(), set())
        with mock.patch.object(modulo, "planejar", return_value=plano), self.assertRaises(OSError):
            modulo.restaurar_arquivos(self.proj, self.ponto, {})
        self.assertEqual(self.retrato(pasta), {"outro": b"o\n"})

    def test_recusa_fora_da_develop_sugere_ir_para_ela(self):
        dica = "vá para a develop e rode de novo"
        externa = self.tmp / "alheia"
        externa.mkdir()
        self.atalho(".forge/fora", externa)
        self.assertNotIn(dica, self.voltar()[1])
        self.git("switch", "-q", "-c", "outra")
        self.assertIn(dica, self.voltar()[1])
        self.git("branch", "-q", "-D", "develop")  # sem `develop`, a cópia parte da branch atual
        self.assertNotIn(dica, self.voltar()[1])

    def recusar_na_branch_nova(self, preparar):
        """A branch de antes não tem o atalho e a `develop` tem; `preparar` roda já fora da `develop`."""
        externa = self.tmp / "alheia"
        externa.mkdir()
        self.git("switch", "-q", "-c", "outra")
        self.git("switch", "-q", "develop")
        self.atalho(".forge/fora", externa)
        self.git("switch", "-q", "outra")
        preparar()
        cabeca = self.git("rev-parse", "HEAD")
        codigo, dito, adds = self.voltar()
        self.assertEqual((codigo, adds), (1, []), dito)
        self.assertEqual(self.retrato(externa), {})
        self.assertEqual(self.git("rev-parse", "HEAD"), cabeca)
        self.assertNotIn("forge/voltar", self.git("branch", "--format=%(refname:short)"))
        self.assertIn("Peça ajuda ao Jarvis. Só o plugin voltou.", dito)
        self.assertNotIn("rode de novo", dito)

    def test_recusa_na_branch_nova_com_a_develop_em_outra_copia(self):
        self.recusar_na_branch_nova(lambda: self.git("worktree", "add", "-q", str(self.tmp / "copia"), "develop"))
        self.assertEqual(self.git("branch", "--show-current"), "outra")

    def test_recusa_na_branch_nova_volta_ao_commit_de_antes_com_o_head_solto(self):
        self.recusar_na_branch_nova(lambda: self.git("switch", "-q", "--detach"))
        self.assertEqual(self.git("branch", "--show-current"), "")

    def test_atalho_que_fica_dentro_da_forge_volta(self):
        self.git("mv", ".forge/fora", ".forge/real")
        self.git("commit", "-q", "-m", "move")
        self.atalho(".forge/fora", "real")
        _, dito, _ = self.voltar()  # o código de saída é o do `git add`, que não registra através de pasta que é atalho
        self.assertNotIn(RECUSA, dito)
        self.assertEqual((self.proj / ".forge" / "real" / "velho").read_text(encoding="utf-8"), "velho\n")

    def test_o_que_nao_seria_copiado_nao_faz_recusar(self):
        externa = self.tmp / "alheia"
        for nome in ("muda", "velho"):
            self.escrever(externa / nome, "alheio\n")
        self.atalho(".forge/fora", externa)
        antes = self.retrato(externa)
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.retrato(externa), antes)
        self.assertEqual((self.proj / ".forge" / "versao").read_text(encoding="utf-8"), "0.0.0\n")

    def test_atualizacao_nao_mesclada_nao_copia_e_nao_confere(self):
        self.git("branch", "forge/upgrade-0.0.1")
        self.git("reset", "-q", "--hard", self.antes)
        self.atalho(".forge/fora", self.tmp / "alheia")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertIn("ainda não foi mesclada", dito)


if __name__ == "__main__":
    unittest.main()
