"""V1.1a: a linha `Guarda: não` só é escrita por `forge-changelog release --sem-guarda`, e só se a release não toca
caminho de guarda desde a maior tag `v` anterior (desenho-versao-patch-2112 §2, itens 1 a 3)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import catraca  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-changelog"
CABECALHO = "# Changelog\n\n## [Não publicado]\n\n## [0.1.0] - 2026-01-01\n### Adicionado\n- **Antigo:** x\n"
FRAGMENTO = "### Corrigido\n- **Docs:** conserta o texto.\n"
GUARDAS_NOVAS = ("scripts/jarvis", ".githooks/pre-push", "migrations/0.5.0/migrar", "stacks/python/pesados.json",
                 "templates/projeto/.githooks/pre-push", "tests/catraca.py",  # E1.3535
                 "tests/neutralidade.py", ".claude/settings.json", ".github/dependabot.yml", ".github/CODEOWNERS",
                 ".github/rulesets/main.json", ".github/pareceres-lista-fechada.json",
                 "templates/projeto/.github/workflows/ci.yml", "templates/projeto/.forge/config.json",
                 "templates/projeto/.devcontainer/devcontainer.json")  # E1.3620
GUARDAS = ("bin/x", "hooks/h.py", "tests/config.json", "docs/regras/R-X.md", ".github/workflows/ci.yml",
           "templates/projeto/.claude/settings.json", *GUARDAS_NOVAS)
AMBIENTE_GIT = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def ambiente():
    base = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GITHUB_")) and k != "CI"}
    return sem_manutencao({**base, **AMBIENTE_GIT})


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=ambiente(), capture_output=True, text=True, check=True).stdout


def forge_changelog(cwd, *args):
    return subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=cwd, env=ambiente(),
                          capture_output=True, text=True)


class Base(unittest.TestCase):
    """Repositório com `v0.0.1` antes de uma mudança em `hooks/` e `v0.1.0` depois dela."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        self.escrever("CHANGELOG.md", CABECALHO)
        self.escrever(".claude-plugin/plugin.json", '{"version": "0.1.0"}\n')
        self.escrever("hooks/h.py", "a\n")
        self.escrever("docs/d.md", "a\n")
        self.commitar()
        git(self.dir, "tag", "v0.0.1")
        self.escrever("hooks/h.py", "b\n")
        self.commitar()
        git(self.dir, "tag", "v0.1.0")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")  # as tags reais são alcançáveis da main

    def escrever(self, caminho, texto):
        arquivo = self.dir / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")

    def commitar(self):
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "mudanca")

    def changelog(self):
        return (self.dir / "CHANGELOG.md").read_text(encoding="utf-8")

    def recusa(self, r, trecho):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(trecho, r.stderr)
        self.assertEqual(self.changelog(), CABECALHO)


class FonteHumanaRecusada(Base):
    def test_fragmento_com_a_linha_e_recusado(self):
        self.escrever("changelog.d/a.md", FRAGMENTO + "- Guarda: não\n")
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01"), "Guarda:")

    def test_fragmento_com_a_linha_so_na_continuacao_e_recusado(self):
        self.escrever("changelog.d/a.md", FRAGMENTO + "  Guarda: não\n")
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01"), "Guarda:")

    def test_nao_publicado_com_a_linha_e_recusado(self):
        texto = CABECALHO.replace("## [Não publicado]\n", "## [Não publicado]\nGuarda: não\n")
        self.escrever("CHANGELOG.md", texto)
        self.escrever("changelog.d/a.md", FRAGMENTO)
        r = forge_changelog(self.dir, "release", "0.2.0", "2026-02-01")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("[Não publicado]", r.stderr)
        self.assertEqual(self.changelog(), texto)

    def test_anexar_recusa_fragmento_com_a_linha(self):
        self.escrever("changelog.d/a.md", FRAGMENTO + "  Guarda: não\n")
        self.recusa(forge_changelog(self.dir, "release", "--anexar", "0.1.0"), "Guarda:")

    def test_anexar_recusa_a_flag(self):
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.recusa(forge_changelog(self.dir, "release", "--anexar", "0.1.0", "--sem-guarda"), "--anexar")


class Conferir(Base):
    """O CI do PR (`conferir --base`) já reprova a linha no fragmento e em `[Não publicado]`."""

    def setUp(self):
        super().setUp()
        git(self.dir, "switch", "-q", "-c", "melhoria/a")

    def test_fragmento_novo_com_a_linha_na_continuacao_reprova(self):
        self.escrever("changelog.d/a.md", FRAGMENTO + "  Guarda: não\n")
        self.commitar()
        r = forge_changelog(self.dir, "conferir", "--base", "develop", "--branch", "melhoria/a")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("Guarda:", r.stderr)

    def test_nao_publicado_com_a_linha_reprova(self):
        """A linha já na base (não é nova no diff) também reprova: o conferir lê a seção inteira."""
        git(self.dir, "switch", "-q", "develop")
        self.escrever("CHANGELOG.md", CABECALHO.replace("## [Não publicado]\n", "## [Não publicado]\n- Guarda: não\n"))
        self.commitar()
        git(self.dir, "switch", "-q", "melhoria/a")
        git(self.dir, "merge", "-q", "--ff-only", "develop")
        self.escrever("docs/d.md", "c\n")
        self.commitar()
        r = forge_changelog(self.dir, "conferir", "--base", "develop", "--branch", "melhoria/a")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("CHANGELOG.md [Não publicado]: linha com 'Guarda:' recusada", r.stderr)

    def test_fragmento_novo_sem_a_linha_passa(self):
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.escrever("docs/d.md", "c\n")
        self.commitar()
        r = forge_changelog(self.dir, "conferir", "--base", "develop", "--branch", "melhoria/a")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class SemGuarda(Base):
    def test_sem_a_flag_a_linha_nunca_sai(self):
        self.escrever("docs/d.md", "c\n")
        self.commitar()
        self.escrever("changelog.d/a.md", FRAGMENTO)
        r = forge_changelog(self.dir, "release", "0.2.0", "2026-02-01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("## [0.2.0] - 2026-02-01\n### Corrigido\n", self.changelog())
        self.assertNotIn("Guarda", self.changelog())

    def test_com_a_flag_e_diff_so_em_docs_grava_a_linha_logo_depois_do_cabecalho(self):
        self.escrever("docs/d.md", "c\n")
        self.commitar()
        self.escrever("changelog.d/a.md", FRAGMENTO)
        r = forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("## [0.2.0] - 2026-02-01\nGuarda: não\n### Corrigido\n", self.changelog())
        self.assertEqual(self.changelog().count("Guarda"), 1)

    def test_com_a_flag_e_diff_em_hooks_recusa(self):
        self.escrever("hooks/h.py", "c\n")
        self.commitar()
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda"), "hooks/h.py")
        self.assertTrue((self.dir / "changelog.d" / "a.md").exists())

    def test_tag_maior_que_a_versao_nova_nao_e_a_anterior(self):
        self.escrever("hooks/h.py", "c\n")
        self.commitar()
        git(self.dir, "tag", "v0.3.0")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")  # alcançável da main: só a forma a exclui
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda"), "desde v0.1.0")

    def test_tag_fora_da_forma_nao_conta(self):
        self.escrever("hooks/h.py", "c\n")
        self.commitar()
        git(self.dir, "tag", "v0.1.5x")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")  # alcançável da main: só a forma a exclui
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda"), "desde v0.1.0")

    def test_sem_tag_anterior_recusa(self):
        git(self.dir, "tag", "-d", "v0.0.1", "v0.1.0")
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda"), "sem tag")


class SemGuardaCabe(Base):
    def test_rc_1_para_cada_caminho_de_guarda(self):
        for caminho in GUARDAS:
            with self.subTest(caminho=caminho):
                git(self.dir, "switch", "-q", "--detach", "v0.1.0")
                self.escrever(caminho, f"{caminho}\n")
                self.commitar()
                r = forge_changelog(self.dir, "sem-guarda-cabe", "v0.1.0", "HEAD")
                self.assertEqual((r.returncode, r.stdout), (1, f"{caminho}\n"), r.stderr)

    def test_rc_0_fora_dos_caminhos_de_guarda(self):
        for caminho in ("docs/d.md", "agents/a.md", "skills/s/SKILL.md", "tests/test_x.py", "templates/projeto/x.md"):
            with self.subTest(caminho=caminho):
                git(self.dir, "switch", "-q", "--detach", "v0.1.0")
                self.escrever(caminho, f"{caminho}\n")
                self.commitar()
                r = forge_changelog(self.dir, "sem-guarda-cabe", "v0.1.0", "HEAD")
                self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_diff_desde_tag_antes_de_hooks_da_rc_1(self):
        r = forge_changelog(self.dir, "sem-guarda-cabe", "v0.0.1", "v0.1.0")
        self.assertEqual((r.returncode, r.stdout), (1, "hooks/h.py\n"), r.stderr)


class CaminhosCompletos(Base):
    """E1.3535: executor, hook de envio, migração, stack e catraca são guarda; a release que os toca não ganha a marca."""

    def partir_de(self, ref):
        git(self.dir, "switch", "-q", "--detach", ref)

    def test_release_que_toca_so_um_deles_e_recusada(self):
        for caminho in GUARDAS_NOVAS:
            with self.subTest(caminho=caminho):
                self.partir_de("v0.1.0")
                self.escrever(caminho, "b\n")
                self.commitar()
                fragmento = self.dir / "changelog.d" / "a.md"
                self.escrever("changelog.d/a.md", FRAGMENTO)
                self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01", "--sem-guarda"), f"({caminho})")
                fragmento.unlink()

    def test_rename_para_fora_conta(self):
        for caminho in GUARDAS_NOVAS:
            with self.subTest(caminho=caminho):
                self.partir_de("v0.1.0")
                self.escrever(caminho, "conteudo que o git veria como rename\n" * 5)
                self.commitar()
                antes = git(self.dir, "rev-parse", "HEAD").strip()
                git(self.dir, "mv", caminho, "docs/fora.md")
                self.commitar()
                r = forge_changelog(self.dir, "sem-guarda-cabe", antes, "HEAD")
                self.assertEqual((r.returncode, r.stdout), (1, f"{caminho}\n"), r.stderr)

    def test_catraca_casa_so_o_arquivo(self):
        for caminho in ("tests/catraca.pyi", "tests/catraca.py.md", "tests/catraca.py/x.md", "docs/tests/catraca.py"):
            with self.subTest(caminho=caminho):
                self.partir_de("v0.1.0")
                self.escrever(caminho, "b\n")
                self.commitar()
                r = forge_changelog(self.dir, "sem-guarda-cabe", "v0.1.0", "HEAD")
                self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)


class AtaquesAosCaminhos(Base):
    """E1.3620: nome com acento e link no lugar da pasta não escapam; o vizinho de nome parecido continua fora."""

    def tocados(self, criar):
        """(rc, stdout) do `sem-guarda-cabe` num commit que só tem o que `criar` põe sobre a v0.1.0."""
        git(self.dir, "switch", "-q", "--detach", "v0.1.0")
        criar()
        self.commitar()
        r = forge_changelog(self.dir, "sem-guarda-cabe", "v0.1.0", "HEAD")
        self.assertEqual(r.stderr, "")
        return r.returncode, r.stdout

    def ligar(self, caminho):
        link = self.dir / caminho
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to("docs")

    def test_vizinho_de_nome_parecido_fica_fora(self):
        for caminho in ("tests/neutralidade.pyi", ".claude/settings.json5", ".github/dependabot.yml.md",
                        ".github/CODEOWNERS.md", ".github/CODEOWNER",".github/rulesets-x/a.json", ".github/pareceres-lista-fechada.json5",
                        "templates/projeto/.github/workflows-x/a.yml", "templates/projeto/.forge/config.json5",
                        "templates/projeto/.devcontainer-x/a.json", "docs/tests/neutralidade.py"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.tocados(lambda: self.escrever(caminho, "b\n")), (0, ""))

    def test_caminho_comum_na_mesma_pasta_fica_fora(self):
        for caminho in (".claude/CLAUDE.md", ".github/pull_request_template.md", "templates/projeto/.forge/x.md",
                        "docs/ação.md"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.tocados(lambda: self.escrever(caminho, "b\n")), (0, ""))

    def test_nome_com_acento_ou_aspas_e_guarda(self):
        for caminho in ("bin/ação.py", ".github/rulesets/regra-é.json", 'hooks/a"b.py'):
            with self.subTest(caminho=caminho):
                rc, saida = self.tocados(lambda: self.escrever(caminho, "b\n"))
                self.assertEqual((rc, len(saida.splitlines())), (1, 1), saida)

    def test_link_no_lugar_da_pasta_ou_do_arquivo_e_guarda(self):
        for caminho in ("migrations", ".github", ".github/rulesets", ".claude", "templates/projeto/.devcontainer",
                        "tests/neutralidade.py", ".github/pareceres-lista-fechada.json", "docs/security/aceites", "docs/security"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.tocados(lambda: self.ligar(caminho)), (1, f"{caminho}\n"))

    def test_pasta_no_lugar_da_lista_fechada_e_guarda(self):
        """A catraca protege a lista fechada por prefixo, que pega a pasta com o nome dela."""
        caminho = ".github/pareceres-lista-fechada.json/a.json"
        self.assertEqual(self.tocados(lambda: self.escrever(caminho, "b\n")), (1, f"{caminho}\n"))

    def test_todo_caminho_que_a_catraca_protege_e_guarda(self):
        vigiados = sorted({f"{p}x" if p.endswith(("/", "_")) else p for p in catraca.VIGIADOS_DO_ROTULO + catraca.ACEITES})
        self.assertGreaterEqual(len(vigiados), 20)
        for caminho in vigiados:
            with self.subTest(caminho=caminho):
                self.assertEqual(self.tocados(lambda: self.escrever(caminho, "b\n")), (1, f"{caminho}\n"))


class GrafiasDaMarca(Base):
    """QA A1: a marca é recusada em outra caixa, com dois-pontos de largura total e com caractere invisível no meio."""

    def test_grafias_recusadas_no_fragmento(self):
        for linha in ("GUARDA: não", "guarda: não", "Guarda\uff1a não", "Gua\u200brda: não", "\uff27uarda: não",
                      "Guarda\u2236 não", "Guarda\ua789 não"):  # QA A3: U+2236 e U+A789 passam pelo NFKC
            with self.subTest(linha=linha):
                self.escrever("changelog.d/a.md", FRAGMENTO + f"  {linha}\n")
                self.recusa(forge_changelog(self.dir, "release", "0.2.0", "2026-02-01"), "Guarda:")


class ConferirMarcaNoChangelog(Base):
    """Seg A1 (S1): no CI do PR, linha com `Guarda:` nova no CHANGELOG.md só vale no PR de release, exata, logo depois
    do cabeçalho da versão do PR."""

    def setUp(self):
        super().setUp()
        git(self.dir, "switch", "-q", "-c", "melhoria/a")

    def conferir(self):
        return forge_changelog(self.dir, "conferir", "--base", "develop", "--branch", "melhoria/a")

    def pr_de_release(self, secao, sob_a_fechada=""):
        texto = CABECALHO.replace("## [0.1.0] - 2026-01-01\n", f"## [0.2.0] - 2026-02-01\n{secao}\n"
                                  f"## [0.1.0] - 2026-01-01\n{sob_a_fechada}")
        self.escrever("CHANGELOG.md", texto)
        self.escrever(".claude-plugin/plugin.json", '{"version": "0.2.0"}\n')
        self.escrever("docs/d.md", "c\n")
        self.commitar()
        return self.conferir()

    def test_s1_linha_sob_versao_fechada_em_pr_comum_reprova(self):
        self.escrever("CHANGELOG.md", CABECALHO.replace("## [0.1.0] - 2026-01-01\n", "## [0.1.0] - 2026-01-01\nGuarda: não\n"))
        self.escrever("bin/x", "malicioso\n")
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.commitar()
        r = self.conferir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("linha com 'Guarda:' recusada", r.stderr)

    def test_linha_no_topo_reprova(self):
        self.escrever("CHANGELOG.md", "Guarda: não\n" + CABECALHO)
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.commitar()
        r = self.conferir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("em 'topo'", r.stderr)

    def test_sem_changelog_no_pr_passa(self):
        (self.dir / "CHANGELOG.md").unlink()
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.commitar()
        r = self.conferir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_marca_do_release_sem_guarda_passa(self):
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bump_manual_com_marca_e_diff_em_bin_reprova(self):
        """Seg A3: subir a versão à mão, tocar bin/ e escrever a marca exata reprova; a marca pede o diff sem guarda."""
        self.escrever("bin/x", "malicioso\n")
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desde v0.1.0 a release toca caminho de guarda (bin/x)", r.stderr)

    def test_bump_manual_sem_marca_e_diff_em_bin_passa(self):
        self.escrever("bin/x", "b\n")
        r = self.pr_de_release("### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_tag_forjada_no_commit_do_pr_nao_e_a_anterior(self):
        """Seg A4 (sonda s4 tag-forjada): tag `v` criada num commit do PR, fora de origin/main, não vira a anterior."""
        self.escrever("bin/x", "malicioso\n")
        self.commitar()
        git(self.dir, "tag", "v0.1.9")
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desde v0.1.0 a release toca caminho de guarda (bin/x)", r.stderr)

    def test_tag_chamada_origin_main_nao_toma_o_lugar_do_remoto(self):
        """Seg A4 (sonda s5 tag-ambigua): a tag `origin/main` no commit do PR não faz a tag forjada alcançável."""
        self.escrever("bin/x", "malicioso\n")
        self.commitar()
        git(self.dir, "tag", "v0.1.9")
        git(self.dir, "tag", "origin/main", "HEAD")
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desde v0.1.0 a release toca caminho de guarda (bin/x)", r.stderr)

    def test_branch_chamada_origin_main_nao_toma_o_lugar_do_remoto(self):
        """Seg A4 (sonda s5 head-ambigua): a branch local `origin/main` também cede ao nome por extenso."""
        self.escrever("bin/x", "malicioso\n")
        self.commitar()
        git(self.dir, "tag", "v0.1.9")
        git(self.dir, "branch", "origin/main", "HEAD")
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desde v0.1.0 a release toca caminho de guarda (bin/x)", r.stderr)

    def test_sem_origin_main_falha_fechada(self):
        git(self.dir, "update-ref", "-d", "refs/remotes/origin/main")
        r = self.pr_de_release("Guarda: não\n### Corrigido\n- **Docs:** x\n")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("origin/main", r.stderr)

    def test_marca_com_versao_do_pr_fora_de_x_y_z_reprova(self):
        texto = CABECALHO.replace("## [0.1.0] - 2026-01-01\n",
                                  "## [0.2.0-rc] - 2026-02-01\nGuarda: não\n### Corrigido\n- **Docs:** x\n\n"
                                  "## [0.1.0] - 2026-01-01\n")
        self.escrever("CHANGELOG.md", texto)
        self.escrever(".claude-plugin/plugin.json", '{"version": "0.2.0-rc"}\n')
        self.commitar()
        r = self.conferir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("fora de X.Y.Z", r.stderr)

    def test_pr_de_release_recusa_marca_fora_do_lugar(self):
        casos = {"longe do cabeçalho": ("### Corrigido\nGuarda: não\n- **Docs:** x\n", ""),
                 "grafia inexata": ("GUARDA: não\n### Corrigido\n- **Docs:** x\n", ""),
                 "versão fechada": ("### Corrigido\n- **Docs:** x\n", "Guarda: não\n")}
        for nome, (secao, sob_a_fechada) in casos.items():
            with self.subTest(nome=nome):
                git(self.dir, "reset", "-q", "--hard", "develop")
                r = self.pr_de_release(secao, sob_a_fechada)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("linha com 'Guarda:' recusada", r.stderr)


class AnexarEntradaSemGuarda(Base):
    """Seg A2 (S2): `release --anexar` a uma entrada com `Guarda:` refaz a conferência do `--sem-guarda`."""

    def setUp(self):
        super().setUp()
        self.entrada = CABECALHO.replace("## [0.1.0]", "## [0.1.1] - 2026-02-01\nGuarda: não\n### Corrigido\n- **Docs:** y\n\n## [0.1.0]")
        self.escrever("CHANGELOG.md", self.entrada)
        self.escrever("docs/d.md", "b\n")
        self.commitar()

    def test_s2_fragmento_de_pr_que_toca_bin_recusado(self):
        self.escrever("bin/x", "malicioso\n")
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.commitar()
        r = forge_changelog(self.dir, "release", "--anexar", "0.1.1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("bin/x", r.stderr)
        self.assertEqual(self.changelog(), self.entrada)
        self.assertTrue((self.dir / "changelog.d" / "a.md").exists())

    def test_fragmento_so_de_docs_anexa(self):
        self.escrever("docs/d.md", "c\n")
        self.escrever("changelog.d/a.md", FRAGMENTO)
        self.commitar()
        r = forge_changelog(self.dir, "release", "--anexar", "0.1.1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("- **Docs:** y\n- **Docs:** conserta o texto.\n", self.changelog())


if __name__ == "__main__":
    unittest.main()
