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
from ambiente_git import sem_manutencao  # noqa: E402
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
            (git("https://github.com/dono/Forge.git", autoUpdate=True), True),   # autoUpdate dentro de `source` não existe no settings: ignorado
            ({"source": "url", "url": "https://github.com/dono/Forge.git"}, False),
            ({"source": "github", "repo": "dono/Forge", "ref": "v0.49.0"}, False),
            ({"source": "github", "repo": "dono/Forge", "autoUpdate": True}, True),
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
        self.assertIn("depois de trocar a fonte", saida)  # review A3: o comando único não é alternativa à troca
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

    def test_auto_update_irmao_de_source_decide_a_igualdade(self):
        """Segurança A3: `autoUpdate` fica na entrada, ao lado de `source`; usuário true e projeto false não são a mesma fonte."""
        mesma, base = self.modulo.mesma_fonte, {"source": "github", "repo": "dono/Forge"}
        self.assertTrue(mesma(base, base))
        self.assertTrue(mesma(base, base, True, True))
        self.assertFalse(mesma(base, base, True, False))
        self.assertFalse(mesma(base, base, False, True))
        self.assertTrue(mesma(base, base, auto_a=1))  # só `True` liga: 1 vale desligado

    def entrada_com(self, caminho, fonte, **irmaos):
        arq = caminho / ".claude" / "settings.json"
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps({"extraKnownMarketplaces": {"forge": {"source": fonte, **irmaos}}}), encoding="utf-8")

    def test_nota_do_projeto_le_o_auto_update_no_nivel_da_entrada(self):
        nota = self.modulo.nota_do_projeto
        with mock.patch.object(self.modulo.fv, "casa", lambda: self.home):
            self.entrada_com(self.home, GIT_MAIN, autoUpdate=True)
            self.entrada_com(self.proj, GITHUB, autoUpdate=False)
            self.assertIn("outra fonte", nota(self.proj))
            self.entrada_com(self.proj, GITHUB, autoUpdate=True)
            self.assertIn("mesma fonte, só escrita de outro jeito", nota(self.proj))
            self.entrada_com(self.home, GIT_MAIN)  # só o projeto liga
            self.assertIn("outra fonte", nota(self.proj))

    def test_settings_do_projeto_link_ou_grande_nao_e_lido(self):
        """Segurança A4: o settings do projeto entra por PR; link (para /dev/zero) e arquivo acima do teto viram 'sem entrada', sem MemoryError."""
        nota = self.modulo.nota_do_projeto
        with mock.patch.object(self.modulo.fv, "casa", lambda: self.home):
            self.entrada_com(self.home, GIT_MAIN)
            arq = self.proj / ".claude" / "settings.json"
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.unlink(missing_ok=True)
            os.symlink("/dev/zero", arq)
            self.assertEqual(nota(self.proj), "")
            arq.unlink()
            alvo = self.tmp / "fonte-no-alvo.json"
            alvo.write_text(json.dumps({"extraKnownMarketplaces": {"forge": {"source": GITHUB}}}), encoding="utf-8")
            os.symlink(alvo, arq)  # link para um settings legível: também não se segue
            self.assertEqual(nota(self.proj), "")
            arq.unlink()
            self.entrada_com(self.proj, GITHUB)
            self.assertIn("mesma fonte", nota(self.proj))
            arq.write_text(json.dumps({"extraKnownMarketplaces": {"forge": {"source": GITHUB}}, "x": "a" * (self.modulo.LIMITE_SETTINGS + 1)}), encoding="utf-8")
            self.assertEqual(nota(self.proj), "")

    def test_entrada_sem_source_ou_que_nao_e_objeto_nao_decide(self):
        entrada = self.modulo._entrada_no_settings
        arq = self.tmp / "s.json"
        for conteudo in ('{"extraKnownMarketplaces": {"forge": "dono/Forge"}}', '{"extraKnownMarketplaces": {"forge": {"autoUpdate": true}}}',
                         '{"extraKnownMarketplaces": {"forge": ["source"]}}', '{"extraKnownMarketplaces": []}', "não é json", "[]"):
            arq.write_text(conteudo, encoding="utf-8")
            with self.subTest(conteudo=conteudo):
                self.assertIsNone(entrada(arq))
        self.assertIsNone(entrada(self.tmp / "nao-existe.json"))


class ForgeInitRecusaLink(Base):
    """V4.3 (review e680e4e A1, segurança A1/A2) e as quatro sondas da volta: o forge-init nunca grava por link, nem fora do projeto."""

    def init(self, *args):
        return subprocess.run(["bash", str(RAIZ / "bin/forge-init"), "--nome", "Demo", "--sem-sandbox", *args],
                              env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)

    def projeto_novo(self):
        proj = self.tmp / "alvo-do-init"
        shutil.rmtree(proj, ignore_errors=True)
        proj.mkdir()
        return proj

    def test_sonda_s1_link_pendente_nao_cria_nada_fora_do_projeto(self):
        proj = self.projeto_novo()
        (proj / ".claude").mkdir()
        os.symlink(self.home / "criado-pelo-init.json", proj / ".claude" / "settings.json")
        r = self.init(str(proj))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.home / "criado-pelo-init.json").exists(), "o init criou o alvo do link pendente")
        self.assertIn("Nada foi mudado", r.stderr)  # a recusa é a de antes do laço, não a do Python
        self.assertEqual(sorted(p.name for p in proj.iterdir()), [".claude"], "recusa antes do laço: nada mais foi criado")

    def test_sonda_s2_forcar_com_link_deixa_o_alvo_igual(self):
        proj = self.projeto_novo()
        (proj / ".claude").mkdir()
        alvo = self.home / "alvo.json"
        alvo.write_text('{"hooks": {}}', encoding="utf-8")
        os.symlink(alvo, proj / ".claude" / "settings.json")
        r = self.init("--forcar", str(proj))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(alvo.read_bytes(), b'{"hooks": {}}')

    def test_forcar_recusa_link_em_qualquer_arquivo_do_modelo(self):
        proj = self.projeto_novo()
        alvo = self.tmp / "claude-md-de-fora.md"
        alvo.write_text("do usuario\n", encoding="utf-8")
        os.symlink(alvo, proj / "CLAUDE.md")
        sem = self.init(str(proj))  # sem --forcar o arquivo existente é só mantido
        self.assertEqual(sem.returncode, 0, sem.stdout + sem.stderr)
        com = self.init("--forcar", str(proj))
        self.assertNotEqual(com.returncode, 0, com.stdout + com.stderr)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "do usuario\n")

    def test_link_pendente_em_arquivo_do_modelo_nao_cria_nada_fora_do_projeto(self):
        """Segurança A5 (E1.2907): sem --forcar, link pendente em CLAUDE.md e em .githooks/pre-push é mantido, não seguido."""
        for rel in ("CLAUDE.md", ".githooks/pre-push"):
            with self.subTest(rel=rel):
                proj = self.projeto_novo()
                fora = self.tmp / ("fora-" + rel.replace("/", "-"))
                fora.unlink(missing_ok=True)
                (proj / rel).parent.mkdir(parents=True, exist_ok=True)
                os.symlink(fora, proj / rel)
                r = self.init(str(proj))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertFalse(fora.exists(), "o init criou o alvo do link pendente fora do projeto")
                self.assertTrue((proj / rel).is_symlink())
                self.assertIn("mantido  " + rel, r.stdout)

    def test_settings_local_que_e_link_e_recusado(self):
        proj = self.projeto_novo()
        self.git("init", "-q", cwd=proj)
        (proj / ".claude").mkdir()
        alvo = self.home / "local-do-usuario.json"
        alvo.write_text("{}", encoding="utf-8")
        os.symlink(alvo, proj / ".claude" / "settings.local.json")
        r = self.init("--sem-versionar", str(proj))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Nada foi mudado", r.stderr)
        self.assertEqual(alvo.read_text(encoding="utf-8"), "{}")

    def test_sonda_seguranca_s2_settings_link_para_o_do_home_com_forcar(self):
        proj = self.projeto_novo()
        (proj / ".claude").mkdir()
        home_settings = self.home / ".claude" / "settings.json"
        home_settings.parent.mkdir(parents=True, exist_ok=True)
        home_settings.write_text('{"hooks": {"Stop": []}, "permissions": {"allow": ["x"]}}', encoding="utf-8")
        antes = home_settings.read_bytes()
        os.symlink(home_settings, proj / ".claude" / "settings.json")
        r = self.init("--forcar", str(proj))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(home_settings.read_bytes(), antes)

    def test_pasta_claude_que_e_link_para_o_do_home_e_recusada(self):
        """Segurança A1: `.claude` do projeto link para `~/.claude`; o último componente não é link, a pasta é."""
        proj = self.projeto_novo()
        home_claude = self.home / ".claude"
        home_claude.mkdir(parents=True, exist_ok=True)
        (home_claude / "settings.json").write_text('{"hooks": {"Stop": []}}', encoding="utf-8")
        antes = (home_claude / "settings.json").read_bytes()
        os.symlink(home_claude, proj / ".claude")
        for args in ((), ("--forcar",)):
            with self.subTest(args=args):
                r = self.init(*args, str(proj))
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual((home_claude / "settings.json").read_bytes(), antes)

    def test_pasta_do_modelo_que_e_link_e_recusada_mesmo_sem_forcar(self):
        """Link em pasta do caminho (aqui `.githooks`, sem --forcar): o arquivo novo iria para fora do projeto; recusa antes do laço."""
        proj = self.projeto_novo()
        fora = self.tmp / "pasta-de-fora"
        fora.mkdir()
        os.symlink(fora, proj / ".githooks")
        r = self.init(str(proj))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Nada foi mudado", r.stderr)
        self.assertEqual(list(fora.iterdir()), [])

    def mesclar(self, destino, prelude=""):
        """Roda o Python de `mesclar_settings` como está no script (sonda de segurança S1): `modelo destino tudo 0`."""
        fonte = (RAIZ / "bin/forge-init").read_text(encoding="utf-8")
        ini = fonte.index("<<'PY'", fonte.index("mesclar_settings() {")) + len("<<'PY'\n")
        codigo = fonte[ini:fonte.index("\nPY\n", ini)]
        modelo = self.tmp / "modelo-de-settings.json"  # um modelo mínimo: o teste não depende do template real
        modelo.write_text('{"permissions": {"allow": ["Bash(ls)"]}, "extraKnownMarketplaces": {}}', encoding="utf-8")
        return subprocess.run([sys.executable, "-c", prelude + "\nimport sys\nexec(compile(sys.stdin.read(), 'mesclar', 'exec'))", str(modelo), str(destino), "tudo", "0"],
                              input=codigo, capture_output=True, text=True, timeout=60)

    def test_sonda_seguranca_s1_python_do_mesclar_recusa_pasta_claude_link(self):
        proj = self.projeto_novo()
        home_claude = self.home / ".claude"
        home_claude.mkdir(parents=True, exist_ok=True)
        (home_claude / "settings.json").write_text('{"hooks": {"Stop": []}}', encoding="utf-8")
        antes = (home_claude / "settings.json").read_bytes()
        os.symlink(home_claude, proj / ".claude")
        r = self.mesclar(proj / ".claude" / "settings.json")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("link simbólico", r.stderr)
        self.assertEqual((home_claude / "settings.json").read_bytes(), antes)

    def test_o_python_do_mesclar_recusa_o_arquivo_link(self):
        proj = self.projeto_novo()
        (proj / ".claude").mkdir()
        alvo = self.home / "mesclar-alvo.json"
        alvo.write_text('{"hooks": {}}', encoding="utf-8")
        os.symlink(alvo, proj / ".claude" / "settings.json")
        r = self.mesclar(proj / ".claude" / "settings.json")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("link simbólico", r.stderr)  # a guarda do Python, não só o O_NOFOLLOW do open
        self.assertEqual(alvo.read_bytes(), b'{"hooks": {}}')

    def test_o_nofollow_barra_a_troca_por_link_depois_da_checagem(self):
        """Defesa em profundidade da gravação (qa A1): com a checagem de link enganada (o arquivo vira link depois dela), o open recusa."""
        proj = self.projeto_novo()
        (proj / ".claude").mkdir()
        alvo = self.home / "troca-tardia.json"
        alvo.write_text('{"hooks": {}}', encoding="utf-8")
        os.symlink(alvo, proj / ".claude" / "settings.json")
        r = self.mesclar(proj / ".claude" / "settings.json", prelude="import pathlib; pathlib.Path.is_symlink = lambda self: False")
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Errno 40", r.stderr)  # ELOOP do open com O_NOFOLLOW, não outro erro do Python
        self.assertEqual(alvo.read_bytes(), b'{"hooks": {}}')


class ForgeInitDestinosConferidos(unittest.TestCase):
    """E900.218: o que o forge-init cria fora do modelo é a lista abaixo, e ele confere cada destino antes de gravar.

    Destino novo fora do modelo entra aqui com o nó que, sendo link, faz o forge-init recusar. O `.git` fica fora da conta."""

    # destino criado -> nó conferido (na pasta de estado a recusa é da pasta, comum aos quatro arquivos)
    COMUNS = {".forge/versao": ".forge/versao",
              **{f".forge/run/{n}": ".forge/run" for n in ("abertura", "agentes.json", "pesado.json", "versao-nova")}}
    MODOS = (((), {**COMUNS, ".gitignore": ".gitignore"}),
             (("--sem-versionar",), {**COMUNS, ".claude/settings.local.json": ".claude/settings.local.json"}))

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-init-destinos-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for pasta in ("home", "temporarios"):
            (self.tmp / pasta).mkdir()
        # AR-4: nada herdado além do PATH
        self.env = sem_manutencao({"PATH": os.environ["PATH"], "HOME": str(self.tmp / "home"), "LANG": "C.UTF-8",
                                   "TMPDIR": str(self.tmp / "temporarios"), "GIT_CONFIG_NOSYSTEM": "1",
                                   "GIT_CONFIG_GLOBAL": os.devnull})

    def projeto_git(self, nome):
        proj = self.tmp / nome
        proj.mkdir()
        subprocess.run(["git", "init", "-q", str(proj)], env=self.env, check=True, capture_output=True, timeout=30)
        return proj

    def init(self, proj, *args):
        return subprocess.run(["bash", str(RAIZ / "bin/forge-init"), "--nome", "Demo", "--sem-sandbox", *args, str(proj)],
                              env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)

    def arquivos(self):
        """Arquivos e links de toda a pasta do teste (projeto, HOME e o resto), sem o interior de `.git`."""
        return {p.relative_to(self.tmp).as_posix() for p in self.tmp.rglob("*")
                if (p.is_symlink() or p.is_file()) and ".git" not in p.relative_to(self.tmp).parts}

    def test_o_criado_fora_do_modelo_e_a_lista_dos_destinos_conferidos(self):
        modelo = RAIZ / "templates/projeto"
        do_modelo = [p.relative_to(modelo).as_posix() for p in modelo.rglob("*") if p.is_file()]
        for indice, (args, conferidos) in enumerate(self.MODOS):
            with self.subTest(args=args):
                proj = self.projeto_git(f"novo-{indice}")
                antes = self.arquivos()
                r = self.init(proj, *args)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                fora_do_modelo = self.arquivos() - antes - {f"{proj.name}/{rel}" for rel in do_modelo}
                self.assertEqual(fora_do_modelo, {f"{proj.name}/{rel}" for rel in conferidos})

    def test_cada_destino_da_lista_e_recusado_por_link_antes_de_gravar(self):
        for indice, (args, conferidos) in enumerate(self.MODOS):
            for numero, no in enumerate(sorted(set(conferidos.values()))):
                with self.subTest(args=args, no=no):
                    proj = self.projeto_git(f"link-{indice}-{numero}")
                    fora = self.tmp / f"fora-{indice}-{numero}"
                    if no == ".forge/run":
                        fora.mkdir()
                    else:
                        fora.write_bytes(b"{}")
                    (proj / no).parent.mkdir(parents=True, exist_ok=True)
                    os.symlink(fora, proj / no)
                    antes = self.arquivos()
                    r = self.init(proj, *args)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn(f"{proj / no} é um link simbólico", r.stderr)
                    self.assertIn("Nada foi mudado", r.stderr)
                    self.assertEqual(self.arquivos(), antes)
                    if fora.is_file():
                        self.assertEqual(fora.read_bytes(), b"{}")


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
