"""v049 E1.3711: o salvamento da área de controle (`forge-check conferencia registrar --modo entrega`) recusa a área com config fora
da lista permitida ou com repositório aninhado, não roda os ganchos dela, e o que grava para uma área comum não muda.
Área, remoto e pasta pessoal são descartáveis; o programa de teste só cria um arquivo-marca."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

FORGE_CHECK = Path(__file__).resolve().parent.parent / "bin" / "forge-check"
ENTREGA = ("conferencia", "registrar", "--pedido", "xpto", "--brief", "xpto-tech-lead-1", "--modo", "entrega", "--rodada", "1",
           "--resultado", "cumpriu", "--merito", "—")
DOC = "docs/pedidos/xpto.md"
GANCHOS = ("pre-commit", "prepare-commit-msg", "commit-msg", "post-commit", "post-index-change", "reference-transaction", "pre-push")


class AreaGitNeutro(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="area-neutra-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home, self.bare = self.tmp / "home", self.tmp / "remoto.git"
        self.area = self.home / ".forge-contrib"
        self.area.mkdir(parents=True)
        self.gravar(self.home / ".gitconfig", "[user]\nname = t\nemail = t@t\n[init]\ndefaultBranch = main\n")
        self.git(self.tmp, "init", "-q", "--bare", str(self.bare))
        remoto_sem_manutencao(self.bare)
        self.git(self.tmp, "init", "-q", str(self.area))
        self.git(self.area, "remote", "add", "origin", str(self.bare))
        self.gravar(self.area / ".gitignore", "/*\n!/.gitignore\n!/docs/\n!/KANBAN.md\n")
        self.gravar(self.area / "KANBAN.md", "# Quadro\n")
        self.gravar(self.area / DOC, "# p\n")

    @staticmethod
    def gravar(caminho, texto):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")

    def ambiente(self):
        limpo = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "CLAUDE_", "XDG_"))}
        return sem_manutencao({**limpo, "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"})

    def git(self, pasta, *args):
        return subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, check=True, env=self.ambiente(),
                              stdin=subprocess.DEVNULL, timeout=60).stdout.strip()

    def registrar(self):
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(self.area), *ENTREGA], capture_output=True, text=True,
                           env=self.ambiente(), stdin=subprocess.DEVNULL, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)  # o aviso não muda o código do registro
        return r.stdout

    def programa(self, caminho, nome):
        """Programa inofensivo: cria a marca com o nome dele e repassa a entrada."""
        self.gravar(caminho, f'#!/bin/sh\ntouch "{self.tmp}/marca-{nome}"\ncat\n')
        caminho.chmod(0o755)
        return caminho

    def marcas(self):
        return sorted(m.name for m in self.tmp.glob("marca-*"))

    def enviados(self):
        return self.git(self.bare, "for-each-ref", "--format=%(refname)")

    def com_filtro(self, repositorio, arquivo, nome):
        self.gravar(repositorio / ".git" / "info" / "attributes", f"{arquivo} filter=x\n")
        self.git(repositorio, "config", "filter.x.clean", str(self.programa(self.tmp / f"filtro-{nome}", nome)))

    def aninhado(self):
        """`docs/outro`: repositório com um commit, um arquivo mudado depois dele e o filtro na config própria."""
        outro = self.area / "docs" / "outro"
        self.git(self.tmp, "init", "-q", str(outro))
        self.gravar(outro / "f", "x\n")
        self.git(outro, "add", "f")
        self.git(outro, "commit", "-q", "-m", "c")
        self.com_filtro(outro, "f", "aninhado")
        self.gravar(outro / ".git" / "info" / "attributes", "f filter=x diff=x\n")
        self.git(outro, "config", "diff.x.textconv", str(self.programa(self.tmp / "conversor", "conversor")))
        self.gravar(outro / "f", "y\n")
        return outro

    def test_add_com_filtro_na_config_recusa_e_diz_como_corrigir(self):
        self.com_filtro(self.area, "*.md", "add")
        saida = self.registrar()
        self.assertEqual((self.marcas(), self.enviados()), ([], ""))
        self.assertRegex(saida, r"área: aviso: a config do git da área .*PERMITIDAS.*--unset-all <chave>`; nada enviado")

    def test_aninhado_novo_recusa_no_indice_e_o_tira_dele(self):
        self.aninhado()
        self.git(self.area, "config", "--global", "diff.submodule", "diff")  # preferência comum: o diff mostra o conteúdo do aninhado
        saida = self.registrar()
        self.assertEqual((self.marcas(), self.enviados()), ([], ""))
        self.assertRegex(saida, r"área: aviso: há repositório dentro da área.*rm --cached <pasta>`; nada enviado")
        self.assertNotIn("160000", self.git(self.area, "ls-files", "-s"))

    def test_aninhado_ja_no_indice_recusa_antes_do_add(self):
        self.aninhado()
        self.git(self.area, "-c", "advice.addEmbeddedRepo=false", "add", "docs/outro")
        self.git(self.area, "commit", "-q", "-m", "c")
        saida = self.registrar()
        self.assertEqual((self.marcas(), self.enviados()), ([], ""))
        self.assertIn("há repositório dentro da área", saida)

    def test_ganchos_da_area_nao_rodam_e_ela_e_salva(self):
        propria = self.tmp / "ganchos"
        for pasta in (self.area / ".git" / "hooks", propria):
            for gancho in GANCHOS:
                self.programa(pasta / gancho, gancho)
        for rodada, pasta in enumerate((None, propria)):
            with self.subTest(pasta=pasta):
                if pasta:
                    self.git(self.area, "config", "core.hooksPath", str(pasta))
                    (self.area / "docs" / "kanban" / "conferencias.md").unlink()
                self.gravar(self.area / DOC, f"# p{rodada}\n")
                saida = self.registrar()
                self.assertEqual((self.marcas(), self.enviados()), ([], "refs/heads/area-salva"))
                self.assertIn("área: salva em origin/area-salva", saida)
                self.assertEqual(self.git(self.bare, "show", f"area-salva:{DOC}"), f"# p{rodada}")

    def test_area_comum_grava_com_os_atributos_e_o_autor_da_pasta_pessoal(self):
        self.gravar(self.home / "atributos", "*.md text\n")
        self.git(self.area, "config", "--global", "core.attributesFile", str(self.home / "atributos"))
        (self.area / DOC).write_bytes(b"# p\r\n")
        self.registrar()
        lido = subprocess.run(["git", "-C", str(self.bare), "cat-file", "blob", f"area-salva:{DOC}"], capture_output=True,
                              check=True, env=self.ambiente(), timeout=60).stdout
        self.assertEqual((lido, self.git(self.bare, "log", "-1", "--format=%an %ae %s", "area-salva")),
                         (b"# p\n", "t t@t area: xpto xpto-tech-lead-1 conferida"))

    def test_config_ilegivel_recusa(self):
        self.assertIn("não consegui ler", carregar_forge_check()._recusa_da_area(self.tmp) or "")


if __name__ == "__main__":
    unittest.main()
