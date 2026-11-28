"""FORGE-CHECK-PARECER-POR-BRANCH (v048 E14.60): no modo só remota do `forge-fechar` a ref do `forge-check pr` é um sha que nenhuma
branch aponta; sem a branch, valia o parecer mais recente do pedido, e o de um item já mesclado na develop (desatualizado pelo diff
seguinte) travou a integração do item seguinte do mesmo pedido. A branch do PR sai então do `branch:` dos pareceres do próprio diff.
Repositório temporário, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_volta_por_delta import Repositorio, carregar_forge_check, git  # noqa: E402

fc = carregar_forge_check()
PEDIDO = "pbr-e1460"
PARECER = {"reviews": "tipo: review\ncontrato: 1\npedido: {pe}\nbranch: {b}\ncommit: {c}\nparecer: aprovado\nrevisor: forge:tech-lead\n"
                      "data: {d}\n",
           "qa": "tipo: qa\ncontrato: 1\npedido: {pe}\nbranch: {b}\ncommit: {c}\nparecer: aprovado\nescopo: completo\nbugs_criticos: 0\n"
                 "bugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\ndata: {d}\n"}


def parecer(pasta, nome, branch, commit, data="2026-11-27", pedido=PEDIDO):
    corpo = PARECER[pasta].format(pe=pedido, b=branch, c=commit, d=data).replace("branch: \n", "")
    return {f"docs/{pasta}/{nome}.md": f"---\n{corpo}---\n# p\n"}


class PareceresDaBranch(Repositorio):
    def setUp(self):
        super().setUp()
        git("switch", "-q", "develop", cwd=self.repo)  # o item A, já mesclado: pareceres mais recentes, desatualizados pela develop
        a = self.commitar({"src/app.txt": "a\n"}, "item a")
        self.commitar({**parecer("reviews", "pbr-a", "melhoria/a", a, "2026-11-28"),
                       **parecer("qa", "pbr-a", "melhoria/a", a, "2026-11-28")}, "pareceres de a")
        git("switch", "-q", "-C", "melhoria/b", "develop", cwd=self.repo)
        self.b = self.commitar({"src/app.txt": "b\n"}, "item b")

    def pareceres_de_b(self, commit=None):
        c = commit or self.b
        return self.commitar({**parecer("reviews", "pbr-b", "melhoria/b", c), **parecer("qa", "pbr-b", "melhoria/b", c)}, "pareceres de b")

    def sem_branch(self, sha):
        """O modo só remota do `forge-fechar`: o head existe no clone e nenhuma branch o aponta."""
        git("switch", "-q", "--detach", sha, cwd=self.repo)
        git("branch", "-q", "-D", "melhoria/b", cwd=self.repo)
        self.assertIsNone(fc.branch_do_sha(self.repo, sha))

    def pr(self, sha, base="develop"):
        with mock.patch.object(fc, "RAIZES_DE_BRIEF", (self.home,)):
            return fc.pr_da_cli(self.repo, PEDIDO, sha, base, conferir=False)

    def test_parecer_de_item_ja_mesclado_nao_trava_o_seguinte(self):
        sha = self.pareceres_de_b()
        self.assertEqual(self.pr("melhoria/b"), [])  # a branch pelo nome, como antes
        self.assertEqual(self.pr(sha), [])  # o sha com uma branch só nele: a dela, como antes
        self.assertEqual(fc.branch_do_sha(self.repo, sha), "melhoria/b")  # pela leitura única das branches de trabalho
        self.sem_branch(sha)
        git("branch", "-q", "homolog", sha, cwd=self.repo)  # uma base do fluxo no sha não é branch de trabalho
        antes =fc.cmd_pr(self.repo, PEDIDO, sha, self.head("develop"))  # a regra de hoje sem branch: o mais recente do pedido (o de A)
        self.assertTrue(any(l.startswith("docs/reviews/pbr-a.md: commit: desatualizado") for l in antes), antes)
        self.assertEqual(self.pr(sha), [])
        self.assertEqual(self.pr(sha, base=None), [])  # sem --base: a develop, como na branch de trabalho
        self.assertEqual(fc.branch_do_pr(self.repo, PEDIDO, None, "develop"), "melhoria/b")  # sem ref: o HEAD solto no sha

    def test_parecer_da_propria_branch_desatualizado_ainda_reprova(self):
        self.pareceres_de_b()
        sha = self.commitar({"src/app.txt": "b2\n"}, "b muda depois do parecer")
        self.sem_branch(sha)
        saida = self.pr(sha)
        self.assertTrue(any(l.startswith("docs/reviews/pbr-b.md: commit: desatualizado") for l in saida), saida)
        self.assertFalse(any("pbr-a" in l for l in saida), saida)

    def test_duas_branches_no_sha_ou_git_que_falha_seguem_a_regra_de_hoje(self):
        sha = self.pareceres_de_b()
        git("branch", "-q", "melhoria/gemea", sha, cwd=self.repo)
        self.assertIsNone(fc.branch_do_pr(self.repo, PEDIDO, sha, "develop"))  # duas no sha: a ambiguidade falha fechada
        self.assertEqual(fc.branch_do_pr(self.repo, PEDIDO, "melhoria/b", "develop"), "melhoria/b")  # a ref nomeia: vem antes do sha
        git("branch", "-q", "melhoria/so", self.head("develop"), cwd=self.repo)  # uma só no sha, sem diff: a dela, sem os pareceres
        self.assertEqual(fc.branch_do_pr(self.repo, PEDIDO, self.head("develop"), "develop"), "melhoria/so")
        self.assertTrue(any(l.startswith("docs/reviews/pbr-a.md: commit:") for l in self.pr(sha)))
        git("branch", "-q", "-D", "melhoria/gemea", cwd=self.repo)
        git_real = fc.git

        def sem_for_each_ref(raiz, *args, **kw):
            return (1, "") if args[:1] == ("for-each-ref",) else git_real(raiz, *args, **kw)
        with mock.patch.object(fc, "git", sem_for_each_ref):
            self.assertIsNone(fc.branch_do_pr(self.repo, PEDIDO, sha, "develop"))  # o git que falha não escolhe pelos pareceres

    def test_branch_dos_pareceres_do_diff(self):
        sha = self.pareceres_de_b()
        self.assertEqual(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "origin/develop"), "melhoria/b")
        self.assertEqual(fc.branch_dos_pareceres(self.repo, PEDIDO, None, "develop"), "melhoria/b")  # sem ref: o HEAD
        self.assertIsNone(fc.branch_dos_pareceres(self.repo, "outro", sha, "develop"))  # parecer de outro pedido não escolhe
        git("branch", "None", "develop", cwd=self.repo)  # sem a base, o diff não parte de um ref de nome qualquer
        self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "homolog"))  # sem a base no clone: a regra de hoje
        self.assertIsNone(fc.branches_de_trabalho(self.repo, None))  # sem o sha, nada (o ref de nome None não conta)
        self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, self.head("develop"), "develop"))  # sem diff

    def test_dois_valores_sem_branch_ou_base_do_fluxo_ficam_com_a_regra_de_hoje(self):
        casos = {"duas branches": parecer("qa", "pbr-b", "melhoria/c", self.b),
                 "sem branch": parecer("reviews", "pbr-b", "", self.b),
                 "base do fluxo": parecer("reviews", "pbr-b", "develop", self.b)}
        for nome, arquivos in casos.items():
            with self.subTest(nome):
                git("reset", "-q", "--hard", self.b, cwd=self.repo)
                extra = {} if nome == "duas branches" else parecer("qa", "pbr-b", "", self.b)
                sha = self.commitar({**parecer("reviews", "pbr-b", "melhoria/b", self.b), **arquivos, **extra}
                                    if nome == "duas branches" else {**arquivos, **extra}, nome)
                self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "develop"))

    def test_branch_de_nome_invalido_fica_com_a_regra_de_hoje(self):  # A2 da segurança: o branch: vai ao gh como argumento
        for nome in ("--repo=x/y", "-x", "origin/melhoria/b", "refs/heads/melhoria/b", "melhoria/a..b", "develop"):
            with self.subTest(nome):
                git("reset", "-q", "--hard", self.b, cwd=self.repo)
                sha = self.commitar({**parecer("reviews", "pbr-b", nome, self.b), **parecer("qa", "pbr-b", nome, self.b)}, "invalido")
                self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "develop"))
        self.assertEqual(fc.branch_de_trabalho_valida(self.repo, "melhoria/b"), "melhoria/b")

    def test_branch_head_fica_com_a_regra_de_hoje(self):  # A6 do review do #978: o branches_de_trabalho também exclui HEAD
        sha = self.commitar({**parecer("reviews", "pbr-b", "HEAD", self.b), **parecer("qa", "pbr-b", "HEAD", self.b)}, "head")
        self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "develop"))
        self.assertIsNone(fc.branch_de_trabalho_valida(self.repo, "HEAD"))
        self.assertEqual(fc.branch_de_trabalho_valida(self.repo, "melhoria/HEAD"), "melhoria/HEAD")  # só o nome exato

    def test_arquivo_fora_das_pastas_de_parecer_nao_escolhe(self):
        sha = self.commitar({**parecer("reviews", "pbr-b", "", self.b), "docs/notas/pbr-b.md": parecer("reviews", "x", "melhoria/z", self.b)
                             ["docs/reviews/x.md"], "docs/reviews/pbr-b.txt": parecer("reviews", "y", "melhoria/z", self.b)["docs/reviews/y.md"],
                             "docs/reviews/solto.md": "sem frontmatter\n"},
                            "fora")
        self.assertIsNone(fc.branch_dos_pareceres(self.repo, PEDIDO, sha, "develop"))


if __name__ == "__main__":
    unittest.main()
