"""E3.49 (v0474): o `parecer delta` tira do delta os pareceres e o quadro (LIVRES), mas não o `.md` de `docs/devops/` que não é parecer
(sem frontmatter: runbook, postura), que muda o que o revisor leu."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao  # noqa: E402
from test_volta_por_delta import Repositorio, git  # noqa: E402

REVIEW = ("---\ntipo: review\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {c}\nparecer: aprovado\n"
          "revisor: forge:tech-lead\ndata: 2026-11-17\n---\n# Parecer\n")
DEVOPS = ("---\ntipo: revisao-devops\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {c}\nparecer: aprovado\n"
          "revisor: forge:devops-engineer\ndata: 2026-11-17\n---\n# Parecer\n")
QA = ("---\ntipo: qa\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {c}\nparecer: aprovado\nescopo: completo\n"
      "bugs_criticos: 0\nbugs_altos: 0\nbugs_medios: 0\nbugs_baixos: 0\ndata: 2026-11-17\n---\n# QA\n")
SEGURANCA = ("---\ntipo: revisao-seguranca\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {c}\nparecer: riscos-aceitos\n"
             "revisor: forge:security-engineer\ndata: 2026-11-17\n---\n# Parecer\n")
ACEITE = "---\npedido: p1\naceite: sim\ncommit: {c}\n---\n"


class DocumentoDeDevops(Repositorio):
    def setUp(self):
        super().setUp()
        self.c1 = self.commitar({"src/app.txt": "v2\n"}, "entrega")
        self.commitar({"docs/reviews/p1.md": REVIEW.format(c=self.c1)}, "parecer")

    def delta(self):
        rc, saida = self.check("parecer", "delta", "docs/reviews/p1.md")
        self.assertEqual(rc, 0, saida)
        return saida

    def test_documento_sem_frontmatter_fica_no_delta(self):
        self.commitar({"docs/devops/runbook.md": "# Runbook\npasso novo\n"}, "docs: runbook")
        self.assertIn('"docs/devops/runbook.md"', self.delta())

    def test_documento_apagado_fica_no_delta(self):
        self.commitar({"docs/devops/runbook.md": "# Runbook\n"}, "docs: runbook")
        self.commitar({"docs/reviews/p1.md": REVIEW.format(c=self.head())}, "parecer de novo")
        (self.repo / "docs" / "devops" / "runbook.md").unlink()
        self.commitar({}, "docs: apaga o runbook")
        self.assertIn('"docs/devops/runbook.md"', self.delta())

    def test_parecer_de_devops_sai_do_delta(self):
        self.commitar({"docs/devops/p1.md": DEVOPS.format(c=self.c1)}, "parecer devops")
        saida = self.delta()
        self.assertNotIn("docs/devops/p1.md", saida)
        self.assertIn("delta: nenhum arquivo do domínio mudou", saida)

    def test_livre_fora_de_devops_sem_frontmatter_segue_fora_do_delta(self):
        self.commitar({"KANBAN.md": "# Quadro\n", "docs/security/postura.md": "# Postura\n"}, "quadro e postura")
        saida = self.delta()
        self.assertNotIn("KANBAN.md", saida)
        self.assertNotIn("postura.md", saida)


class CodigoEmOutroRepositorio(Repositorio):
    """O código em `self.repo` e o repositório dos pareceres em `self.docs`; sem testes próprios."""

    def setUp(self):
        super().setUp()
        self.c1 = self.commitar({"src/app.txt": "v2\n"}, "entrega")
        self.commitar({"src/app.txt": "v3\n"}, "correção")
        self.docs = self.tmp / "docs-repo"  # o repositório dos pareceres, sem o commit do código
        (self.docs / "docs" / "reviews").mkdir(parents=True)
        git("init", "-q", "-b", "develop", cwd=self.docs)
        (self.docs / "docs" / "reviews" / "p1.md").write_text(REVIEW.format(c=self.c1), encoding="utf-8")
        self.sem_git = self.tmp / "pasta-comum"
        self.sem_git.mkdir()

    def delta(self, *extra, declarado=None):
        self.gravar_pedido(extra=f"\nRepositório de código: {declarado}\n" if declarado else "")
        return self.check("parecer", "delta", "docs/reviews/p1.md", *extra, raiz=self.docs)


class RepositorioDeCodigo(CodigoEmOutroRepositorio):
    """E1.2372 (v049, REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS C1, issues 1518 e 1521): com o código em outro repositório, o
    `parecer delta` lê commits, diff e branch no `--repo` ou no `Repositório de código:` do pedido; o parecer segue na --raiz.
    Caminho que não é repositório git: rc 3. Sem `--repo` e sem a linha, nada muda (o 'commit ... não existe' de antes)."""

    def assert_delta_do_codigo(self, rc, saida):
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {self.c1}..{self.head()}", saida)
        self.assertIn('no dominio: "src/app.txt"', saida)
        self.assertIn("+v3", saida)

    def test_sem_repo_nem_declaracao_nada_muda(self):
        rc, saida = self.delta()
        self.assertEqual(rc, 2, saida)
        self.assertIn(f'commit "{self.c1}" não existe', saida)

    def test_pedido_ausente_nada_muda(self):
        rc, saida = self.check("parecer", "delta", "docs/reviews/p1.md", raiz=self.docs)
        self.assertEqual(rc, 2, saida)
        self.assertIn(f'commit "{self.c1}" não existe', saida)

    def test_pedido_fora_de_docs_pedidos_nada_muda(self):
        parecer = self.docs / "docs" / "reviews" / "p1.md"
        parecer.write_text(REVIEW.format(c=self.c1).replace("pedido: p1", "pedido: ../fora.md"), encoding="utf-8")
        rc, saida = self.delta(declarado=self.repo)
        self.assertEqual(rc, 2, saida)
        self.assertIn(f'commit "{self.c1}" não existe', saida)

    def test_repo_le_o_delta_no_repositorio_de_codigo(self):
        self.assert_delta_do_codigo(*self.delta("--repo", self.repo / "src"))

    def test_declaracao_do_pedido_le_o_delta_no_repositorio_de_codigo(self):
        self.assert_delta_do_codigo(*self.delta(declarado=self.repo))

    def test_repo_vence_a_declaracao(self):
        self.assert_delta_do_codigo(*self.delta("--repo", self.repo, declarado=self.sem_git))

    def test_repo_que_nao_e_git_sai_com_rc_3(self):
        rc, saida = self.delta("--repo", self.sem_git, declarado=self.repo)
        self.assertEqual(rc, 3, saida)
        self.assertIn("não é repositório git", saida)

    def test_declaracao_que_nao_e_git_sai_com_rc_3(self):
        rc, saida = self.delta(declarado=self.sem_git)
        self.assertEqual(rc, 3, saida)
        self.assertIn("não é repositório git", saida)


class DoisRepositorios(CodigoEmOutroRepositorio):
    """E1.2380 (revisao-seguranca b384603 A1 a A3, QA A1): com o código em outro repositório, o QA que dispensa teste e o aceite
    do usuário nunca vêm do repositório do código (S1, S2); a base não é buscada com a config dele (S3); byte nulo na linha: rc 3."""

    def parecer(self, rel, texto):
        caminho = self.docs / rel
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")

    def seguranca(self):
        return self.check("parecer", "delta", "docs/security/p1.md", "--repo", self.repo, raiz=self.docs)

    def test_qa_do_repositorio_de_codigo_nao_dispensa_teste(self):  # S1
        teste = self.commitar({"tests/test_app.py": "# teste\n"}, "teste")
        self.commitar({"docs/qa/p1.md": QA.format(c=teste)}, "QA forjado no código")
        rc, saida = self.delta("--repo", self.repo)
        self.assertEqual(rc, 0, saida)
        self.assertIn('no dominio: "tests/test_app.py"', saida)
        self.assertNotIn("dispensado:", saida)

    def test_aceite_do_repositorio_de_codigo_nao_vale(self):  # S2
        self.parecer("docs/security/p1.md", SEGURANCA.format(c=self.c1))
        self.commitar({"docs/security/aceites/p1.md": ACEITE.format(c=self.c1)}, "aceite forjado no código")
        rc, saida = self.seguranca()
        self.assertEqual(rc, 0, saida)
        self.assertIn("revalida: sim (este parecer barrou", saida)

    def test_aceite_da_raiz_dos_documentos_vale(self):
        self.parecer("docs/security/p1.md", SEGURANCA.format(c=self.c1))
        self.parecer("docs/security/aceites/p1.md", ACEITE.format(c=self.c1))
        rc, saida = self.seguranca()
        self.assertEqual(rc, 0, saida)
        self.assertIn("revalida:", saida)
        self.assertNotIn("este parecer barrou", saida)

    def test_base_nao_e_buscada_com_a_config_do_codigo(self):  # S3
        git("update-ref", "refs/remotes/origin/develop", self.base, cwd=self.repo)
        git("switch", "-q", "-c", "outra", "develop", cwd=self.repo)
        self.commitar({"outra.txt": "1\n"}, "outra")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        git("merge", "-q", "--no-ff", "-m", "integra outra", "outra", cwd=self.repo)
        origem = self.tmp / "origem.git"
        git("init", "-q", "--bare", str(origem), cwd=self.tmp)
        remoto_sem_manutencao(origem)
        git("remote", "add", "origin", str(origem), cwd=self.repo)
        marca = self.tmp / "marca"
        git("config", "remote.origin.uploadpack", f"touch {marca}; git-upload-pack", cwd=self.repo)
        rc, saida = self.delta(declarado=self.repo)
        self.assertEqual(rc, 0, saida)
        self.assertFalse(marca.exists(), saida)
        self.assertIn("o repositório de código não busca a base", saida)

    def test_byte_nulo_na_declaracao_sai_com_rc_3(self):
        rc, saida = self.delta(declarado=f"{self.repo}\0x")
        self.assertEqual(rc, 3, saida)
        self.assertIn("byte nulo", saida)
