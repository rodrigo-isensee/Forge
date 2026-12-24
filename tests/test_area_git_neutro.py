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

    def acusa(self, nome, antes, depois=b"\n", linha=2, impresso=None):
        """v052 E900.49: o valor falso, entre `antes` e `depois`, é acusado com nome e linha, e nada é commitado nem enviado.
        `impresso`: o nome como o aviso o escreve, quando não é igual ao do disco."""
        falso = "gh" + "p_" + "a1" * 18
        (self.area / nome).write_bytes(antes + falso.encode() + depois)
        saida = self.registrar()
        self.assertIn(f"área: aviso: segredo em {impresso or nome}:{linha} (GitHub); nada enviado", saida)
        self.assertNotIn(falso, saida)
        self.assertEqual((self.enviados(), self.git(self.area, "for-each-ref"), self.git(self.area, "ls-files")), ("", "", ""))

    def test_credencial_em_arquivo_que_o_atributo_da_por_binario(self):
        self.gravar(self.area / "docs" / ".gitattributes", "*.md -diff\n")
        self.acusa(DOC, b"# p\n")

    def test_credencial_em_arquivo_com_byte_nulo(self):
        self.acusa("docs/dados.bin", b"\x00\xff\xfe\n")

    def test_credencial_em_linha_que_comeca_como_cabecalho(self):
        self.acusa(DOC, b"++ b/docs/outro.md\n++ ")

    def test_credencial_depois_de_retorno_de_carro_na_mesma_linha(self):
        self.acusa(DOC, b"# p\nx\r")

    def test_credencial_em_arquivo_com_nome_acentuado(self):
        self.acusa("docs/ação nova.md", b"# p\n")

    def test_credencial_em_arquivo_que_o_git_poe_entre_aspas(self):
        """O cabeçalho traz `"b/docs/diz \\"oi\\" aqui.md"` e um `\\t`: o aviso sai sem a aspa de fora e sem o `b/`."""
        self.acusa('docs/diz "oi" aqui.md', b"# p\n", impresso='docs/diz \\"oi\\" aqui.md')

    def test_credencial_no_segundo_arquivo_leva_o_nome_dele(self):
        self.gravar(self.area / "docs" / "a.md", "# a\n")
        self.acusa("docs/b.md", b"# b\n")

    def test_credencial_em_arquivo_com_conversor_da_pasta_pessoal(self):
        self.gravar(self.area / "docs" / ".gitattributes", "*.md diff=x\n")
        self.git(self.area, "config", "--global", "diff.x.textconv", f'touch "{self.tmp}/marca-conversor"; true')
        self.acusa(DOC, b"# p\n")
        self.assertEqual(self.marcas(), [])

    def test_imagem_comum_e_salva_sem_mudar(self):
        imagem = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + bytes(range(256)) * 8
        (self.area / "docs" / "tela.png").write_bytes(imagem)
        self.assertIn("área: salva em origin/area-salva", self.registrar())
        lido = subprocess.run(["git", "-C", str(self.bare), "cat-file", "blob", "area-salva:docs/tela.png"], capture_output=True,
                              check=True, env=self.ambiente(), timeout=60).stdout
        self.assertEqual(lido, imagem)

    def test_busca_que_nao_le_o_preparado_recusa(self):
        self.git(self.area, "add", DOC)
        self.git(self.area, "commit", "-q", "-m", "c")
        antes, blob = self.git(self.area, "rev-parse", "HEAD"), self.git(self.area, "rev-parse", f"HEAD:{DOC}")
        (self.area / ".git" / "objects" / blob[:2] / blob[2:]).unlink()  # a versão anterior some: o git não monta a comparação
        self.gravar(self.area / DOC, "# outro\n")
        self.assertIn("área: aviso: não consegui ler o que ia ser salvo", self.registrar())
        self.assertEqual((self.enviados(), self.git(self.area, "rev-parse", "HEAD")), ("", antes))

    def test_config_ilegivel_recusa(self):
        self.assertIn("não consegui ler", carregar_forge_check()._recusa_da_area(self.tmp) or "")


if __name__ == "__main__":
    unittest.main()
