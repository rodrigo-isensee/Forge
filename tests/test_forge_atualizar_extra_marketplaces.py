"""E1.2527: `forge atualizar` com extraKnownMarketplaces.forge declarada no settings do usuário ou na configuração gerenciada.

O Claude Code (2.1.348, provado num HOME temporário) recusa `claude plugin marketplace add <url>#v<nova> --scope user` quando essa
entrada existe com outra fonte ("its source doesn't match its extraKnownMarketplaces entry in user or managed settings"); só passa a
fonte exata que ele grava: git, endereço com `.git` e ref da tag. Antes, o forge atualizar avançava a develop local, tentava a troca,
era recusado e revertia. Agora para antes de mexer, com os dois caminhos. A CLI falsa imita a recusa (`claude-falha`).
Mesmo ambiente sem rede de `test_atualizar` (Base)."""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_atualizar import ATUALIZAR, Base  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent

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


class ConciliacaoDeFonte(Base):
    """PR-4 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO (V4.1 a V4.4, V4.6, V4.7): a fonte de confiança nunca sai do projeto."""

    @classmethod
    def setUpClass(cls):
        carregador = importlib.machinery.SourceFileLoader("forge_atualizar_fonte", str(ATUALIZAR))
        cls.modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
        carregador.exec_module(cls.modulo)

    def declarar_no_usuario(self, fonte):
        self.escrever_home(".claude/settings.json", json.dumps({"extraKnownMarketplaces": {"forge": {"source": fonte}}}))

    def instalar_no_usuario(self, versao):
        self.escrever_home(".claude/plugins/installed_plugins.json",
                           json.dumps({"version": 2, "plugins": {"forge@forge": [{"scope": "user", "version": versao}]}}))

    def test_tabela_de_pares_so_o_equivalente_e_igual(self):
        base = {"source": "github", "repo": "dono/Forge"}
        git = lambda url, **extra: {"source": "git", "url": url, **extra}  # noqa: E731
        casos = [
            (git("https://github.com/dono/Forge.git"), True),
            (git("https://github.com/dono/Forge.git", ref="main"), True),
            (git("https://github.com/dono/Forge"), True),
            (git("https://github.com/dono/Forge.git/"), False),
            (git("https://github.com/dono/Forge-x.git"), False),
            (git("https://github.com/dono/forge.git"), False),
            (git("https://github.com.exemplo.invalid/dono/Forge.git"), False),
            (git("https://github.com/dono/Forge.git", ref="v0.49.0"), False),
            (git("https://github.com/dono/Forge.git", autoUpdate=True), False),
            ({"source": "url", "url": "https://github.com/dono/Forge.git"}, False),
            ({"source": "github", "repo": "dono/Forge", "ref": "v0.49.0"}, False),
            ({"source": "github", "repo": "dono/Forge", "autoUpdate": True}, False),
            ("dono/Forge", False),
        ]
        for fonte, igual in casos:
            with self.subTest(fonte=fonte):
                self.assertEqual(self.modulo.mesma_fonte(base, fonte), igual)
                self.assertEqual(self.modulo.mesma_fonte(fonte, base), igual)

    def test_partes_da_fonte_recusa_o_que_nao_da_para_decidir(self):
        """Ramos de falha de `_partes_da_fonte` (V4.2): cada guarda devolve None em vez de quebrar ou de igualar."""
        partes = self.modulo._partes_da_fonte
        for fonte in (
            "dono/Forge", None, ["dono/Forge"],                                  # não é objeto
            {"source": "github", "repo": 5}, {"source": "github"},               # repo que não é texto
            {"source": "git", "url": 5}, {"source": "git"},                       # url que não é texto
            {"source": "git", "url": "http://github.com/dono/Forge.git"},         # não é https
            {"source": "git", "url": "https://github.com/Forge.git"},             # sem dono
            {"source": "git", "url": "https://github.com/dono/Forge/extra.git"},  # caminho com mais de dois níveis
            {"source": "github", "repo": "dono/Forge", "ref": 5},                 # ref que não é texto
            {"source": "url", "repo": "dono/Forge"},                              # outro tipo com repo: só github vale
            {"source": "url", "url": "https://github.com/dono/Forge.git"},        # outro tipo com url: só git vale
        ):
            with self.subTest(fonte=fonte):
                self.assertIsNone(partes(fonte))
        self.assertEqual(partes({"source": "git", "url": "https://github.com/dono/Forge.git"}), ("github.com", "dono/Forge", "main", False))

    def test_duas_fontes_indecidiveis_nao_sao_a_mesma_fonte(self):
        """Dois `None` iguais não são igualdade: `pa is not None` segura o caso."""
        self.assertFalse(self.modulo.mesma_fonte("dono/Forge", "dono/Forge"))
        self.assertFalse(self.modulo.mesma_fonte({"source": "url", "url": "x"}, {"source": "url", "url": "x"}))

    def test_ref_ausente_vale_main_e_o_campo_e_ref(self):
        mesma = self.modulo.mesma_fonte
        base = {"source": "github", "repo": "dono/Forge"}
        self.assertTrue(mesma(base, {"source": "github", "repo": "dono/Forge", "ref": "main"}))
        self.assertFalse(mesma(base, {"source": "github", "repo": "dono/Forge", "ref": "master"}))
        self.assertFalse(mesma(base, {"source": "github", "repo": "dono/Forge", "ref": "v1"}))
        self.assertFalse(mesma({"source": "github", "repo": "dono/Forge", "ref": "v1"}, {"source": "github", "repo": "dono/Forge", "ref": "v2"}))

    def settings_com(self, caminho, fonte):
        arq = caminho / ".claude" / "settings.json"
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps({"extraKnownMarketplaces": {"forge": {"source": fonte}}}), encoding="utf-8")

    def test_nota_do_projeto_so_fala_quando_os_dois_lados_declaram(self):
        nota = self.modulo.nota_do_projeto
        with mock.patch.object(self.modulo.fv, "casa", lambda: self.home):
            (self.proj / ".claude" / "settings.json").unlink(missing_ok=True)
            (self.home / ".claude" / "settings.json").unlink(missing_ok=True)
            self.assertEqual(nota(self.proj), "")
            self.settings_com(self.home, GIT_MAIN)       # só o usuário declara
            self.assertEqual(nota(self.proj), "")
            (self.home / ".claude" / "settings.json").unlink()
            self.settings_com(self.proj, GIT_MAIN)       # só o projeto declara
            self.assertEqual(nota(self.proj), "")

    def test_nota_do_projeto_distingue_mesma_fonte_de_outra(self):
        nota = self.modulo.nota_do_projeto
        with mock.patch.object(self.modulo.fv, "casa", lambda: self.home):
            self.settings_com(self.home, GIT_MAIN)
            self.settings_com(self.proj, GITHUB)
            self.assertIn("mesma fonte, só escrita de outro jeito", nota(self.proj))
            self.settings_com(self.proj, {"source": "github", "repo": "outro/Forge"})
            self.assertIn("outra fonte", nota(self.proj))
            self.assertNotIn("mesma fonte", nota(self.proj))

    def test_usuario_com_e_sem_ref_contra_o_modelo_do_projeto(self):
        modelo = {"source": "github", "repo": "dono/Forge"}
        self.assertTrue(self.modulo.mesma_fonte({"source": "git", "url": "https://github.com/dono/Forge.git"}, modelo))
        self.assertTrue(self.modulo.mesma_fonte({"source": "git", "url": "https://github.com/dono/Forge.git", "ref": "main"}, modelo))
        self.assertFalse(self.modulo.mesma_fonte({"source": "git", "url": "https://github.com/dono/Forge.git", "ref": "v0.50.2"}, modelo))

    def test_plugin_do_usuario_ja_na_versao_nao_readiciona_a_marketplace(self):
        """Aceite 4: o par do incidente (usuário git ref main) com o plugin já na versão alvo: sem add, sem erro da CLI, rc 0."""
        self.publicar("9.9.0")
        (self.fake / "claude-falha").write_text("#v9.9.0", encoding="utf-8")
        self.declarar_no_usuario(GIT_MAIN)
        self.instalar_no_usuario("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertEqual([c for c in self.chamadas_do_claude() if " marketplace " in c and " add " in c], [])
        self.assertNotIn("its source doesn't match", saida)
        self.assertIn("não readicionei a marketplace", saida)

    def test_versao_do_forge_versao_do_projeto_nao_prova_nada(self):
        """V4.4: `.forge/versao` do projeto em 9.9.0 com o plugin do usuário velho: o caminho de hoje (para antes do add)."""
        self.publicar("9.9.0")
        self.escrever(".forge/versao", "9.9.0\n")
        self.git("commit", "-q", "-am", "chore: versao")
        self.declarar_no_usuario(GIT_MAIN)
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("its source doesn't match its extraKnownMarketplaces entry", saida)

    def test_so_o_escopo_do_usuario_conta(self):
        self.escrever_home(".claude/plugins/installed_plugins.json", json.dumps(
            {"version": 2, "plugins": {"forge@forge": [{"scope": "project", "projectPath": str(self.proj), "version": "9.9.0"}]}}))
        with mock.patch.object(self.modulo.fv, "casa", lambda: self.home):
            self.assertFalse(self.modulo.plugin_do_usuario_na_versao("9.9.0"))
            self.instalar_no_usuario("9.9.0")
            self.assertTrue(self.modulo.plugin_do_usuario_na_versao("9.9.0"))
            self.assertFalse(self.modulo.plugin_do_usuario_na_versao("9.9.1"))

    def test_mensagem_traz_o_comando_unico_com_a_fonte_fixada_e_nao_escreve_o_settings(self):
        self.publicar("9.9.0")
        self.declarar_no_usuario(GIT_MAIN)
        self.escrever(".claude/settings.json", json.dumps({"extraKnownMarketplaces": {"forge": {"source": {"source": "github", "repo": "outro/Forge"}}}}))
        self.git("commit", "-q", "-am", "chore: fonte do projeto")
        antes = (self.home / ".claude" / "settings.json").read_bytes()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn(f"claude plugin marketplace add {self.publicado}#v9.9.0 --scope user", saida)
        self.assertIn("não é a de confiança", saida)
        self.assertEqual((self.home / ".claude" / "settings.json").read_bytes(), antes)
        self.assertEqual([c for c in self.chamadas_do_claude() if " marketplace " in c and (" add " in c or " remove " in c)], [])

    def test_forge_init_recusa_settings_que_e_link_simbolico(self):
        alvo = self.tmp / "settings-do-usuario.json"
        alvo.write_text('{"hooks": {}}\n', encoding="utf-8")
        (self.proj / ".claude").mkdir(exist_ok=True)
        (self.proj / ".claude" / "settings.json").unlink(missing_ok=True)
        os.symlink(alvo, self.proj / ".claude" / "settings.json")
        r = subprocess.run(["bash", str(RAIZ / "bin/forge-init"), "--nome", "Demo", "--sem-sandbox", str(self.proj)],
                           env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("link simbólico", r.stderr)
        self.assertEqual(alvo.read_text(encoding="utf-8"), '{"hooks": {}}\n')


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
