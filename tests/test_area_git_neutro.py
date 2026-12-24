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
LIMITE = 5 << 20  # o maior arquivo que a área salva, em bytes
CONSERTO = ("abra o arquivo na linha indicada, apague a senha ou chave, troque-a no serviço que a criou (a antiga deixa de valer) e "
            "salve de novo")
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

    def acusa(self, nome, antes, depois=b"\n", linha=2, impresso=None, codificacao="ascii"):
        """v052 E900.49: o valor falso, entre `antes` e `depois`, é acusado com nome e linha, e nada é commitado nem enviado.
        `impresso`: o nome como o aviso o escreve, quando não é igual ao do disco."""
        falso = "gh" + "p_" + "a1" * 18
        (self.area / nome).write_bytes(antes + falso.encode(codificacao) + depois)
        saida = self.registrar()
        self.assertIn(f"área: aviso: segredo em {impresso or nome}:{linha} (GitHub): {CONSERTO}; nada enviado", saida)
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

    def test_credencial_em_texto_de_dois_bytes_por_letra(self):
        """Nas duas ordens de byte, e depois de um caractere nulo, que separa palavras e não some."""
        for codificacao in ("utf-16-le", "utf-16-be"):
            with self.subTest(codificacao=codificacao):
                antes, depois = (t.encode(codificacao) for t in ("\ufeff# p\ncampo\0", "\r\n"))
                self.acusa("docs/notas.txt", antes, depois, codificacao=codificacao)
                (self.area / "docs" / "kanban" / "conferencias.md").unlink()

    def test_credencial_logo_depois_de_um_byte_nulo(self):
        self.acusa("docs/dados.bin", b"# p\ncampo\0")

    def test_linha_do_aviso_nao_muda_com_a_preferencia_de_juntar_trechos(self):
        self.git(self.area, "config", "--global", "diff.interHunkContext", "20")
        self.gravar(self.area / DOC, "x\n" * 9)
        self.git(self.area, "add", DOC)
        self.git(self.area, "commit", "-q", "-m", "c")
        self.gravar(self.area / DOC, "y\n" + "x\n" * 7 + "gh" + "p_" + "a1" * 18 + "\n")
        self.assertIn(f"segredo em {DOC}:9 (GitHub)", self.registrar())

    def recusa_o_limite(self, *nomes, motivo="arquivo grande", conserto="até 5 MB por arquivo; tire-o da pasta e salve de novo"):
        saida = self.registrar()
        self.assertIn(f"área: aviso: {motivo} em {', '.join(nomes)}: a área só salva {conserto}; nada enviado", saida)
        self.assertEqual((self.enviados(), self.git(self.area, "ls-files", "--", *nomes)), ("", ""))

    def test_arquivo_grande_recusa_com_qualquer_nome_antes_da_busca(self):
        nomes = ("docs/ação.bin", 'docs/diz "oi".bin', "docs/simples.bin")
        for nome in nomes:
            (self.area / nome).write_bytes(b"gh" + b"p_" + b"a1" * 18 + b"\n" + b"x" * LIMITE)
        self.recusa_o_limite(*nomes)

    def test_arquivo_grande_renomeado_recusa(self):
        antigo = self.area / "docs" / "antigo.bin"
        antigo.write_bytes(b"x" * (LIMITE + 1))
        self.git(self.area, "add", "docs/antigo.bin")
        self.git(self.area, "commit", "-q", "-m", "c")
        antigo.rename(self.area / "docs" / "novo.bin")
        self.recusa_o_limite("docs/novo.bin")

    def test_atalho_para_outro_arquivo_recusa(self):
        (self.area / "docs" / "atalho ção").symlink_to("../KANBAN.md")
        self.recusa_o_limite("docs/atalho ção", motivo="atalho", conserto="arquivo comum; tire o atalho da pasta e salve de novo")

    def sem_objeto(self, nome):
        """Apaga o objeto do repositório: o git deixa de ler a árvore ou o arquivo dele."""
        (self.area / ".git" / "objects" / nome[:2] / nome[2:]).unlink()

    def test_lista_do_preparado_que_o_git_nao_le_recusa(self):
        self.git(self.area, "add", DOC)
        self.git(self.area, "commit", "-q", "-m", "c")
        self.sem_objeto(self.git(self.area, "rev-parse", "HEAD^{tree}"))
        self.assertIsNone(carregar_forge_check()._preparados(self.area))  # nunca a lista vazia, que passaria por nada a salvar
        self.assertIn("área: aviso: não consegui ler a lista do que ia ser salvo", self.registrar())
        self.assertEqual(self.enviados(), "")

    def test_tamanho_que_o_git_nao_le_recusa(self):
        self.git(self.area, "add", "KANBAN.md")
        self.git(self.area, "commit", "-q", "-m", "c")  # com commit anterior, seguir adiante enviaria a área sem o arquivo
        os.utime(self.area / DOC, (1, 1))  # mais velho que o índice: o `add` seguinte não regrava o objeto
        self.git(self.area, "add", DOC)
        self.sem_objeto(self.git(self.area, "rev-parse", f":{DOC}"))
        self.assertIsNone(carregar_forge_check()._preparados(self.area))  # nunca um tamanho inventado
        saida = self.registrar()
        self.assertEqual(self.enviados(), "")
        self.assertIn("área: aviso: não consegui ler a lista do que ia ser salvo", saida)

    def test_arquivos_comuns_apagados_e_renomeados_sao_salvos_como_estao(self):
        self.gravar(self.area / ".gitignore", "/*\n!/.gitignore\n!/docs/\n!/KANBAN.md\n!/corpo-*.md\n")
        for nome in ("corpo-ação.md", "docs/apagado ção.md", "docs/antes.md"):
            self.gravar(self.area / nome, f"# {nome}\n" * 5)
        (self.area / "docs" / "grande.bin").write_bytes(b"x" * (LIMITE + 1))
        self.git(self.area, "add", "-A")
        self.git(self.area, "commit", "-q", "-m", "c")
        for nome in ("corpo-ação.md", "docs/apagado ção.md", "docs/grande.bin"):
            (self.area / nome).unlink()
        (self.area / "docs" / "antes.md").rename(self.area / "docs" / 'depois "ção".md')
        (self.area / "docs" / "latin.txt").write_bytes("ação\n".encode("latin-1"))
        (self.area / "docs" / "dois.txt").write_bytes("ação\n".encode("utf-16"))
        (self.area / "docs" / "no-limite.bin").write_bytes(b"x" * LIMITE)
        self.salva_o_que_esta_no_disco()

    def salva_o_que_esta_no_disco(self):
        """A área é salva, e o remoto fica com os mesmos nomes (em bytes) e conteúdos da pasta: nada a mais nem a menos."""
        self.assertIn("área: salva em origin/area-salva", self.registrar())
        arvore = subprocess.run(["git", "-C", str(self.bare), "ls-tree", "-r", "-z", "area-salva"], capture_output=True, check=True,
                                env=self.ambiente(), timeout=60).stdout.decode("utf-8", "surrogateescape").split("\0")
        salvos = {nome: dados.split()[2] for dados, nome in (e.split("\t", 1) for e in arvore if e)}
        disco = [a for a in self.area.rglob("*") if a.is_file() and ".git" not in a.relative_to(self.area).parts]
        self.assertEqual(salvos, {str(a.relative_to(self.area)): self.git(self.area, "hash-object", str(a)) for a in disco})

    def test_nome_fora_do_utf8_e_salvo_mudado_renomeado_e_apagado(self):
        """v052 E900.89: na raiz da área e numa pasta dela, com o nome em latin-1."""
        self.gravar(self.area / ".gitignore", "/*\n!/.gitignore\n!/docs/\n!/KANBAN.md\n!/corpo-*.md\n")
        fica, muda, sai, antes, depois, novo = (
            [self.area / f"{pasta}corpo-{n}-ação.md".encode("latin-1").decode("utf-8", "surrogateescape") for pasta in ("", "docs/")]
            for n in ("fica", "muda", "sai", "antes", "depois", "novo"))
        for arquivo in (*fica, *muda, *sai, *antes):
            self.gravar(arquivo, "# x\n")
        self.salva_o_que_esta_no_disco()
        (self.area / "docs" / "kanban" / "conferencias.md").unlink()  # a mesma rodada não se registra duas vezes
        for arquivo in (*muda, *novo):
            self.gravar(arquivo, "# y\n")
        for arquivo in sai:
            arquivo.unlink()
        for de, para in zip(antes, depois):
            de.rename(para)
        self.salva_o_que_esta_no_disco()

    def test_aviso_diz_quantos_ficaram_fora_da_lista(self):
        """v052 E900.89: cinco nomes no aviso e a conta do resto; com cinco ao todo, nenhuma conta."""
        falso = "gh" + "p_" + "a1" * 18 + "\n"
        casos = {"atalho": lambda a: a.symlink_to("../KANBAN.md"), "arquivo grande": lambda a: a.write_bytes(b"x" * (LIMITE + 1)),
                 "segredo": lambda a: a.write_text(falso, encoding="ascii")}
        for motivo, criar in casos.items():
            marca = ":1 (GitHub)" if motivo == "segredo" else ""
            for total, resto in ((5, ""), (7, " e mais 2")):
                with self.subTest(motivo=motivo, total=total):
                    arquivos = [self.area / "docs" / f"n{i}.md" for i in range(total)]
                    for arquivo in arquivos:
                        criar(arquivo)
                    lista, saida = ", ".join(f"docs/n{i}.md{marca}" for i in range(5)), self.registrar()
                    for arquivo in (*arquivos, self.area / "docs" / "kanban" / "conferencias.md"):
                        arquivo.unlink()  # antes de conferir: o caso seguinte parte da área limpa
                    self.assertIn(f"área: aviso: {motivo} em {lista}{resto}: ", saida)

    def test_config_ilegivel_recusa(self):
        self.assertIn("não consegui ler", carregar_forge_check()._recusa_da_area(self.tmp) or "")


if __name__ == "__main__":
    unittest.main()
