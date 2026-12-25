"""E1.3676 (v049): o hook `salvar` lê e grava a cópia sem abrir repositório aninhado, e salva o mesmo que antes.

O hook inteiro roda em repositórios de brinquedo no TMPDIR, com a montagem do `SalvarAoParar` (tests/test_hooks.py). A isca
só cria um arquivo-marca; `aninhado` prova antes que ela dispara no git comum, para a ausência da marca valer."""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

TESTES = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTES))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(TESTES.parent / "hooks"))
import salvar  # noqa: E402
import test_hooks  # noqa: E402  (o módulo, não a classe: importada aqui, os testes dela rodariam de novo)

git = test_hooks.git  # a classe `test_hooks.SalvarAoParar` não ganha nome aqui: o unittest a rodaria de novo


class SalvarGitNeutro(unittest.TestCase):
    m = test_hooks.SalvarAoParar
    _pasta_temporaria, clonar, brief, citar, gravar = m._pasta_temporaria, m.clonar, m.brief, m.citar, m.gravar
    parar, log, commits, salvo = m.parar, m.log, m.commits, m.salvo
    del m

    def setUp(self):
        test_hooks.SalvarAoParar.setUp(self)
        self.marca = self.tmp / "marca"
        self.brief()
        prazo = mock.patch.object(salvar, "FIM", time.monotonic() + 60)  # o FIM nasce no import; o prazo é deste teste
        prazo.start()
        self.addCleanup(prazo.stop)

    def aninhado(self, caminho="hooks/sub", no_commit=False):
        """Repositório em `caminho`, no índice da cópia (ou já no commit dela), com um arquivo mudado e a isca armada."""
        pasta = self.copia / caminho
        pasta.mkdir(parents=True)
        git("init", "-q", cwd=pasta)
        git("config", "user.email", "t@example.com", cwd=pasta)
        git("config", "user.name", "Teste", cwd=pasta)
        (pasta / "f").write_text("a\n", encoding="utf-8")
        git("add", "f", cwd=pasta)
        git("commit", "-q", "-m", "n", cwd=pasta)
        git("add", caminho, cwd=self.copia)
        if no_commit:
            git("commit", "-q", "-m", "s", cwd=self.copia)
        isca = self.tmp / "isca"
        isca.write_text(f"#!/bin/sh\ntouch '{self.marca}'\ncat\n", encoding="utf-8")
        isca.chmod(0o755)
        git("config", "filter.z.clean", str(isca), cwd=pasta)
        (pasta / ".git" / "info").mkdir(exist_ok=True)
        (pasta / ".git" / "info" / "attributes").write_text("* filter=z\n", encoding="utf-8")
        (pasta / "f").write_text("b\n", encoding="utf-8")
        os.utime(pasta / "f", (1, 1))
        git("status", "--porcelain", cwd=self.copia)
        self.assertTrue(self.marca.exists(), "a isca não dispara no git comum: o teste não provaria nada")
        self.marca.unlink()
        return pasta

    def parar_sem_marca(self):
        try:
            self.parar()
        finally:  # a marca primeiro: é ela que prova o defeito, não o erro que o hook registrou
            self.assertFalse(self.marca.exists(), "o hook abriu o repositório aninhado")

    def mudados(self):
        """{caminho: modo novo} do commit do HEAD da cópia."""
        linhas = git("diff-tree", "-r", "--no-commit-id", "--no-renames", "HEAD", cwd=self.copia).stdout.splitlines()
        return {nome: campos.split()[1] for campos, _, nome in (linha.partition("\t") for linha in linhas)}

    def test_conteudo_mudado_no_aninhado_nao_impede_o_resto(self):
        self.aninhado(no_commit=True)
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar_sem_marca()
        self.assertEqual((self.salvo(), self.mudados()), ("x = 1\n", {"hooks/x.py": "100644"}))
        self.assertIn("1 arquivo(s) salvo(s) na cópia", self.log())

    def test_so_conteudo_mudado_no_aninhado_nao_faz_commit(self):
        self.aninhado(no_commit=True)
        self.parar_sem_marca()
        self.assertEqual(self.commits(), "2")
        self.assertIn("melhoria/x nada salvo; 1 repositório(s) aninhado(s) no escopo, conteúdo não conferido", self.log())

    def mudar_e_voltar(self, aninhado):
        """Aninhado no commit e um arquivo do escopo mudado no índice, mas igual ao HEAD na pasta: nada a gravar."""
        self.aninhado(aninhado, no_commit=True)
        self.gravar({"hooks/x.py": "x = 1\n"})
        git("add", "hooks/x.py", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 0\n"})

    def test_nada_a_gravar_com_aninhado_no_escopo(self):
        self.mudar_e_voltar("hooks/sub")
        self.parar_sem_marca()
        self.assertEqual(self.commits(), "2")
        self.assertIn("melhoria/x nada a salvar", self.log())

    def test_nada_a_gravar_com_aninhado_fora_do_escopo(self):
        self.mudar_e_voltar("fora/sub")
        self.parar_sem_marca()
        self.assertEqual(self.commits(), "2")
        self.assertIn("melhoria/x nada a salvar", self.log())

    def com_diff(self, codigo):
        """O `salvar` com o git de verdade, menos o código de saída do `diff`."""
        real = salvar.git_da_copia
        return mock.patch.object(salvar, "git_da_copia", lambda c, *a: (codigo, b"") if a[0] == "diff" else real(c, *a))

    def test_mudanca_desfeita_depois_da_conferencia(self):
        self.mudar_e_voltar("hooks/sub")
        with self.com_diff(1):
            salvar.salvar(self.copia, "melhoria/x", ["hooks/x.py"])
        self.assertFalse(self.marca.exists(), "o commit abriu o repositório aninhado")

    def test_conferencia_com_erro_nao_chega_ao_commit(self):
        self.gravar({"hooks/x.py": "x = 1\n"})
        for codigo in (128, -9):
            with self.subTest(codigo), self.com_diff(codigo), self.assertRaisesRegex(RuntimeError, f"git diff saiu com {codigo}"):
                salvar.salvar(self.copia, "melhoria/x", ["hooks/x.py"])
        self.assertEqual(self.commits(), "1")

    def test_saida_1_do_add_ou_do_commit_e_erro(self):
        """Só no `diff` a saída 1 quer dizer que há o que gravar; nos outros, nada foi salvo e o hook não diz que foi."""
        self.gravar({"hooks/x.py": "x = 1\n"})
        real = salvar.git_da_copia
        for comando in ("add", "commit"):
            falso = mock.patch.object(salvar, "git_da_copia", lambda c, *a: (1, b"") if a[0] == comando else real(c, *a))
            with self.subTest(comando), falso, self.assertRaisesRegex(RuntimeError, f"git {comando} saiu com 1"):
                salvar.salvar(self.copia, "melhoria/x", ["hooks/x.py"])
        self.assertEqual(self.commits(), "1")

    def test_aninhado_fora_do_escopo_nao_gera_linha(self):
        self.aninhado("fora/sub", no_commit=True)
        self.parar_sem_marca()
        self.assertEqual((self.commits(), self.log()), ("2", ""))

    def test_aninhado_novo_no_indice_segue_salvo(self):
        self.aninhado()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar_sem_marca()
        self.assertEqual((self.salvo(), self.mudados()), ("x = 1\n", {"hooks/sub": "160000", "hooks/x.py": "100644"}))

    def test_troca_de_commit_do_aninhado_segue_salva(self):
        pasta = self.aninhado(no_commit=True)
        git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.marca.unlink(missing_ok=True)  # o commit do próprio teste dispara a isca
        self.parar_sem_marca()
        self.assertEqual(self.mudados(), {"hooks/sub": "160000"})
        self.assertEqual(git("rev-parse", "HEAD:hooks/sub", cwd=self.copia).stdout, git("rev-parse", "HEAD", cwd=pasta).stdout)

    def test_so_o_aninhado_no_escopo_nao_leva_o_resto_ao_indice(self):
        self.aninhado()
        self.gravar({"notas.txt": "fora\n", "docs/b.md": "fora\n"})
        self.parar_sem_marca()
        self.assertEqual(self.mudados(), {"hooks/sub": "160000"})
        self.assertEqual(git("diff", "--cached", "--name-only", cwd=self.copia).stdout, "", "o que é de fora do escopo fica fora do índice")

    def test_caminho_acima_do_aninhado_fica_fora_do_add(self):
        self.aninhado("hooks/y/zz")
        arquivos = ["hooks/x.py", "hooks/y", "hooks/y/z", "hooks/y/zz", "hooks/y/zzz"]
        self.assertEqual(salvar.fora_dos_aninhados(self.copia, arquivos), ["hooks/x.py", "hooks/y/z", "hooks/y/zzz"],
                         "nome parecido não é caminho acima")

    def test_indice_ilegivel_nao_chega_ao_add(self):
        chamadas = []

        def falso(copia, *args):
            chamadas.append(args[0])
            return (128, b"") if args[0] == "ls-files" else (0, b"")
        with mock.patch.object(salvar, "git_da_copia", falso), self.assertRaisesRegex(RuntimeError, "git ls-files saiu com 128"):
            salvar.salvar(self.copia, "melhoria/x", ["hooks/x.py"])
        self.assertEqual(chamadas, ["ls-files"])

    def test_trabalho_comum_segue_salvo(self):
        """Controle: mudado, apagado e novo já no índice (também com nome fora do ASCII) seguem salvos."""
        self.gravar({"hooks/x.py": "x = 1\n", "hooks/novo.py": "n\n", "hooks/não é.py": "a\n"})
        git("add", "hooks/novo.py", "hooks/não é.py", cwd=self.copia)
        (self.copia / "docs" / "a.md").unlink()
        self.parar_sem_marca()
        nomes = git("diff-tree", "-r", "-z", "--no-commit-id", "--name-status", "HEAD", cwd=self.copia).stdout.split("\0")
        self.assertEqual(dict(zip(nomes[1::2], nomes[::2])),
                         {"docs/a.md": "D", "hooks/novo.py": "A", "hooks/não é.py": "A", "hooks/x.py": "M"})
        self.assertIn("4 arquivo(s) salvo(s) na cópia", self.log())

    def no_commit(self, *caminhos):
        """Os arquivos já no último commit da cópia, cada um com o próprio nome como conteúdo."""
        self.gravar({c: f"{c}\n" for c in caminhos})
        git("--literal-pathspecs", "add", "--", *caminhos, cwd=self.copia)
        git("commit", "-q", "-m", "c", cwd=self.copia)

    def situacao(self):
        """{caminho: situação} do commit WIP; a troca de nome sai como remoção e arquivo novo."""
        self.assertTrue(git("log", "-1", "--format=%s", cwd=self.copia).stdout.startswith("chore(wip):"), "nada foi salvo")
        nomes = git("diff-tree", "-r", "-z", "--no-commit-id", "--no-renames", "--name-status", "HEAD", cwd=self.copia).stdout.split("\0")
        return dict(zip(nomes[1::2], nomes[::2]))

    def test_git_rm_nao_impede_o_resto(self):
        """v052 E900.142: arquivo, pasta e nome com curinga, que não leva junto o que ele casaria."""
        self.no_commit("hooks/a.py", "hooks/d/1", "hooks/d/2", "hooks/*")
        git("--literal-pathspecs", "rm", "-q", "-r", "--", "hooks/a.py", "hooks/d", "hooks/*", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.situacao(), {"hooks/a.py": "D", "hooks/d/1": "D", "hooks/d/2": "D", "hooks/*": "D", "hooks/x.py": "M"})

    def test_so_o_git_rm_nao_leva_o_que_e_de_fora(self):
        git("rm", "-q", "hooks/x.py", cwd=self.copia)
        self.gravar({"notas.txt": "fora\n", "docs/b.md": "fora\n", "docs/a.md2": "fora\n"})
        git("add", "docs/a.md2", cwd=self.copia)
        self.parar()
        self.assertEqual(self.situacao(), {"hooks/x.py": "D"})
        self.assertEqual(git("status", "--porcelain", cwd=self.copia).stdout.splitlines(), ["M  docs/a.md2", " M notas.txt", "?? docs/b.md"],
                         "o que é de fora do escopo fica como o agente deixou")

    def test_novo_no_indice_e_apagado_nao_impede_o_resto(self):
        self.gravar({"hooks/novo.py": "n\n", "hooks/x.py": "x = 1\n"})
        git("add", "hooks/novo.py", cwd=self.copia)
        (self.copia / "hooks" / "novo.py").unlink()
        self.parar()
        self.assertEqual(self.situacao(), {"hooks/x.py": "M"})

    def test_git_mv_dentro_e_para_fora_do_escopo(self):
        self.no_commit("hooks/a.py", "hooks/b.py")
        git("mv", "hooks/a.py", "hooks/a2.py", cwd=self.copia)
        git("mv", "hooks/b.py", "docs/b2.py", cwd=self.copia)
        self.parar()
        self.assertEqual(self.situacao(), {"hooks/a.py": "D", "hooks/a2.py": "A", "hooks/b.py": "D"})
        self.assertEqual(git("status", "--porcelain", cwd=self.copia).stdout, "A  docs/b2.py\n", "a ponta de fora segue preparada")

    def test_pasta_removida_que_vira_link_para_fora_segue_recusada(self):
        """Com o mesmo nome do lado de fora, arquivo ou link quebrado: o `add` recusa e nada de fora entra no commit."""
        self.no_commit("hooks/d/1", "hooks/e/1")
        git("rm", "-q", "-r", "hooks/d", "hooks/e", cwd=self.copia)
        for pasta in ("d", "e"):
            (self.tmp / pasta).mkdir()
        (self.tmp / "d" / "1").write_text("de fora\n", encoding="utf-8")
        (self.tmp / "e" / "1").symlink_to("nao-existe")
        (self.copia / "hooks").mkdir(exist_ok=True)
        for pasta in ("d", "e"):
            with self.subTest(pasta):
                elo = self.copia / "hooks" / pasta
                elo.symlink_to(self.tmp / pasta)
                self.parar(erro="git add saiu com 128")
                self.assertEqual((self.commits(), self.log()), ("2", ""))
                elo.unlink()
                (self.raiz / ".forge" / "run" / "erros.log").unlink()

    def excluir(self, *padroes):
        with open(self.copia / ".git" / "info" / "exclude", "a", encoding="utf-8") as f:
            f.write("".join(f"{p}\n" for p in padroes))

    def virar_pasta(self, caminho, dentro=None):
        (self.copia / caminho).unlink()
        (self.copia / caminho).mkdir()
        if dentro:
            (self.copia / caminho / dentro).write_text("d\n", encoding="utf-8")

    def preparados(self):
        return sorted(git("diff", "--cached", "-z", "--no-renames", "--name-status", cwd=self.copia).stdout.split("\0")[:-1])

    def test_arquivo_que_vira_pasta_nao_impede_o_resto(self):
        """v052 E900.213 (casos 1, 3 e 5): com não rastreado, vazia, só com ignorado, com repositório e no escopo exato."""
        self.no_commit("hooks/a", "hooks/é b", "hooks/v", "hooks/i", "hooks/r")
        self.excluir("*.tmp")
        for caminho, dentro in (("hooks/a", "x"), ("hooks/é b", "x"), ("hooks/v", None), ("hooks/i", "y.tmp"),
                                ("hooks/r", None), ("docs/a.md", "x")):
            self.virar_pasta(caminho, dentro)
        git("init", "-q", "hooks/r/sub", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual((self.situacao(), self.preparados()), ({"hooks/x.py": "M"}, []))
        self.assertIn("1 arquivo(s) salvo(s) na cópia, sem envio; 6 caminho(s) de fora", self.log())

    def test_pasta_com_arquivo_no_indice_grava_a_remocao(self):
        self.no_commit("hooks/a")
        self.virar_pasta("hooks/a", "x")
        git("add", "hooks/a/x", cwd=self.copia)
        self.gravar({"hooks/a/solto": "s\n", "hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.situacao(), {"hooks/a": "D", "hooks/a/x": "A", "hooks/x.py": "M"})

    def test_ignorado_retirado_do_indice_segue_retirado(self):
        """v052 E900.213 (casos 4 e 5): arquivo, pasta, espaço e acento, curinga; a retirada segue preparada."""
        nomes = ["hooks/a", "hooks/é b", "hooks/[b]", "hooks/d/1"]
        self.no_commit(*nomes)
        git("--literal-pathspecs", "rm", "-q", "-r", "--cached", "--", *nomes, cwd=self.copia)
        self.excluir("hooks/a", "hooks/é b", "hooks/\\[b]", "hooks/d/")
        self.gravar({**{n: "segredo\n" for n in nomes}, "hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual((self.situacao(), self.preparados()),
                         ({"hooks/x.py": "M"}, sorted(["D"] * 4 + nomes)))
        self.assertIn("1 arquivo(s) salvo(s) na cópia, sem envio; 4 caminho(s) de fora", self.log())

    def test_so_o_ignorado_retirado_nao_faz_commit(self):
        git("rm", "-q", "--cached", "docs/a.md", cwd=self.copia)
        self.excluir("docs/a.md")
        self.gravar({"notas.txt": "fora\n"})
        git("add", "notas.txt", cwd=self.copia)
        self.parar()
        self.assertEqual((self.commits(), self.preparados()), ("1", sorted(["D", "docs/a.md", "M", "notas.txt"])))
        self.assertIn("melhoria/x nada salvo; 1 caminho(s) de fora", self.log())

    def test_de_fora_e_resto_igual_ao_ultimo_commit(self):
        git("rm", "-q", "--cached", "docs/a.md", cwd=self.copia)
        self.excluir("docs/a.md")
        self.gravar({"hooks/x.py": "x = 1\n"})
        git("add", "hooks/x.py", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 0\n"})
        self.parar()
        self.assertIn("igual ao último commit; 1 caminho(s) de fora", self.log())

    def test_o_que_o_git_aceita_segue_salvo(self):
        """Controles (casos 8, 11 e 15): link para pasta, repositório com commit no lugar do arquivo e `git rm` recriado."""
        self.no_commit("hooks/a", "hooks/l")
        for nome in ("hooks/a", "hooks/l"):
            (self.copia / nome).unlink()
        (self.copia / "hooks" / "l").symlink_to(self.tmp)
        git("init", "-q", "hooks/a", cwd=self.copia)
        git("-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", "n", cwd=self.copia / "hooks" / "a")
        git("rm", "-q", "hooks/x.py", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 2\n"})
        self.parar()
        self.assertEqual(self.mudados(), {"hooks/a": "160000", "hooks/l": "120000", "hooks/x.py": "100644"})
        self.assertEqual(self.salvo(), "x = 2\n")

    def test_aninhado_preparado_sem_o_git_dele_segue_salvo(self):
        pasta = self.aninhado(no_commit=True)
        git("commit", "-q", "--allow-empty", "-m", "n2", cwd=pasta)
        self.marca.unlink(missing_ok=True)
        git("add", "hooks/sub", cwd=self.copia)
        self.marca.unlink(missing_ok=True)
        (pasta / ".git").rename(self.tmp / "git-do-aninhado")
        self.parar_sem_marca()
        self.assertIn("1 arquivo(s) salvo(s) na cópia", self.log())
        self.assertNotIn("de fora", self.log(), "o que era repositório aninhado não é pasta no lugar de arquivo")

    def test_so_pergunta_dos_ignorados_com_candidato_e_para_no_erro(self):
        real, chamadas, com_erro = salvar.git_da_copia, [], []

        def falso(copia, *args):
            chamadas.append(args[:2])  # o erro só na segunda metade: na primeira, a pergunta a mais falha na asserção
            return (128, b"") if com_erro and args[:2] == ("ls-files", "-o") else real(copia, *args)
        self.gravar({"hooks/x.py": "x = 1\n"})
        with mock.patch.object(salvar, "git_da_copia", falso):
            git("rm", "-q", "docs/a.md2", cwd=self.copia)
            salvar.salvar(self.copia, "melhoria/x", ["hooks/x.py", "docs/a.md2"])
            self.assertEqual([c for c in chamadas if c[0] == "ls-files"], [("ls-files", "-s")])
            git("rm", "-q", "--cached", "docs/a.md", cwd=self.copia)
            com_erro.append(True)
            with self.assertRaisesRegex(RuntimeError, "git ls-files -o saiu com 128"):
                salvar.salvar(self.copia, "melhoria/x", ["docs/a.md"])
        self.assertEqual(self.commits(), "2")


if __name__ == "__main__":
    unittest.main()
