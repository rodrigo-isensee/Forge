"""E1.2527: `forge atualizar` com extraKnownMarketplaces.forge declarada no settings do usuário ou na configuração gerenciada.

O Claude Code (2.1.348, provado num HOME temporário) recusa `claude plugin marketplace add <url>#v<nova> --scope user` quando essa
entrada existe com outra fonte ("its source doesn't match its extraKnownMarketplaces entry in user or managed settings"); só passa a
fonte exata que ele grava: git, endereço com `.git` e ref da tag. Antes, o forge atualizar avançava a develop local, tentava a troca,
era recusado e revertia. Agora para antes de mexer, com os dois caminhos. A CLI falsa imita a recusa (`claude-falha`).
Mesmo ambiente sem rede de `test_atualizar` (Base)."""
import importlib.machinery
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_atualizar import ATUALIZAR, Base  # noqa: E402

GIT_MAIN = {"source": "git", "url": "https://github.com/dono/Forge.git", "ref": "main"}  # a do projeto que achou o defeito
GITHUB = {"source": "github", "repo": "dono/Forge"}


class DeclaradaNoUsuario(Base):
    def declarar(self, fonte):
        self.escrever_home(".claude/settings.json", json.dumps({"extraKnownMarketplaces": {"forge": {"source": fonte}}}))

    def develop_remota_avancada(self):
        """A develop do remoto um commit à frente da local: o forge atualizar a avançaria antes da troca do plugin."""
        self.git("switch", "-q", "-c", "outra")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: outra pessoa")
        self.git("push", "-q", "origin", "HEAD:develop")
        self.git("switch", "-q", "main")
        return self.git("rev-parse", "develop")

    def assert_parou_antes_de_mexer(self, codigo, saida, develop):
        self.assertEqual(codigo, 1, saida)
        self.assertIn("Não mudei nada.", saida)
        self.assertIn("its source doesn't match its extraKnownMarketplaces entry", saida)
        self.assertIn("claude plugin marketplace update forge", saida)
        self.assertIn("claude plugin update forge@forge --scope user", saida)
        self.assertEqual([c for c in self.chamadas_do_claude() if " marketplace add " in c], [])
        self.assertEqual(self.git("rev-parse", "develop"), develop, "a develop local não pode avançar")
        self.assertEqual(self.pontos(), [])

    def test_git_url_na_main_para_antes_de_mexer_com_os_comandos_certos(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")  # a recusa da CLI real
        self.declarar(GIT_MAIN)
        develop = self.develop_remota_avancada()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assert_parou_antes_de_mexer(codigo, saida, develop)
        self.assertIn(f"{self.home / '.claude' / 'settings.json'}: https://github.com/dono/Forge.git#main", saida)
        self.assertNotIn("(configuração gerenciada:", saida)

    def test_github_repo_sem_ref_tambem_para(self):
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        self.declarar(GITHUB)
        develop = self.develop_remota_avancada()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assert_parou_antes_de_mexer(codigo, saida, develop)

    def test_fixada_em_outra_tag_do_mesmo_endereco_para(self):
        self.publicar("9.9.0")
        self.declarar({"source": "git", "url": str(self.publicado), "ref": "v0.1.0"})
        develop = self.develop_remota_avancada()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assert_parou_antes_de_mexer(codigo, saida, develop)

    def test_outro_endereco_com_a_mesma_tag_para(self):
        self.publicar("9.9.0")
        self.declarar({"source": "git", "url": "https://exemplo.test/outro/Forge.git", "ref": "v9.9.0"})
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertEqual([c for c in self.chamadas_do_claude() if " marketplace add " in c], [])

    def test_a_fonte_exata_da_troca_segue_e_atualiza(self):
        """A entrada que a CLI grava ao registrar a tag (git, endereço, ref vX.Y.Z) não é recusada: o forge atualizar segue."""
        self.publicar("9.9.0")
        self.declarar({"source": "git", "url": str(self.publicado), "ref": "v9.9.0"})
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn(f"claude plugin marketplace add {self.publicado}#v9.9.0 --scope user", self.chamadas_do_claude())


class DeclaradaNaConfiguracaoGerenciada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        carregador = importlib.machinery.SourceFileLoader("forge_atualizar_extra_marketplaces", str(ATUALIZAR))
        cls.modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
        carregador.exec_module(cls.modulo)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-gerenciada-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "home").mkdir()
        self.gerenciada = self.tmp / "etc"
        (self.gerenciada / "managed-settings.d").mkdir(parents=True)
        for remendo in (mock.patch.object(self.modulo, "GERENCIADOS", (self.gerenciada,)),
                        mock.patch.object(self.modulo.fv, "casa", lambda: self.tmp / "home")):
            remendo.start()
            self.addCleanup(remendo.stop)

    def declarar(self, rel, fonte):
        (self.gerenciada / rel).write_text(json.dumps({"extraKnownMarketplaces": {"forge": {"source": fonte}}}), encoding="utf-8")

    def test_arquivo_gerenciado_e_a_pasta_d_contam_e_sao_marcados(self):
        self.declarar("managed-settings.json", GIT_MAIN)
        self.declarar("managed-settings.d/10-forge.json", GITHUB)
        achadas, alvo = self.modulo.marketplace_declarada("https://github.com/dono/Forge", "9.9.0")
        self.assertEqual(alvo, {"source": "git", "url": "https://github.com/dono/Forge.git", "ref": "v9.9.0"})
        self.assertEqual([(a.name, f, g) for a, f, g in achadas],
                         [("managed-settings.json", "https://github.com/dono/Forge.git#main", True), ("10-forge.json", "dono/Forge", True)])
        texto = self.modulo.explicar_declarada(achadas, alvo, "9.9.0")
        self.assertIn("(configuração gerenciada:", texto)
        self.assertIn("peça a quem a administra", texto)

    def test_sem_entrada_ou_com_a_fonte_exata_nada_e_achado(self):
        self.declarar("managed-settings.json", {"source": "git", "url": "https://github.com/dono/Forge.git", "ref": "v9.9.0"})
        (self.gerenciada / "managed-settings.d" / "quebrado.json").write_text("{", encoding="utf-8")
        self.assertEqual(self.modulo.marketplace_declarada("https://github.com/dono/Forge", "9.9.0")[0], [])

    def test_fonte_que_nao_e_objeto_e_achada(self):
        self.declarar("managed-settings.json", "dono/Forge")
        achadas, _ = self.modulo.marketplace_declarada("https://github.com/dono/Forge", "9.9.0")
        self.assertEqual([(f, g) for _, f, g in achadas], [('"dono/Forge"', True)])


if __name__ == "__main__":
    unittest.main()
