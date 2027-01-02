"""E1.2326 BRIEF-REPO-DE-CODIGO-FORA-SEM-PUSH-NEM-CLONE (v049, 2ª parte): `forge-check brief gerar --codigo-em <repositório>`.
Com o código num repositório diferente do de controle (o que guarda o pedido e os briefs), o brief sai sem `git push` e sem
`forge-copia clone`: a cópia é `git worktree add --no-track -b <b> <destino> <base>` no repositório do código e a entrega é o
commit local. Sem a opção, a saída não muda. Caminho que não é repositório git, ou é o próprio de controle, é recusado. Não depende de rede."""
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (dev-exemplo): implementação do recurso X.
- E1.2 (revisor-exemplo): review do recurso X.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01): "A".
"""
AMBIENTE = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}


def git(pasta, *args):
    r = subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True, text=True, env=sem_manutencao(AMBIENTE), timeout=60)
    return r.stdout.strip()


def commit(pasta, nome):
    (pasta / nome).write_text(nome + "\n", encoding="utf-8")
    git(pasta, "add", nome)
    git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome)
    return git(pasta, "rev-parse", "HEAD")


def repositorio(pasta, arquivos):
    pasta.mkdir(parents=True)
    git(pasta, "init", "-q", "-b", "develop")
    for rel, texto in arquivos.items():
        (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
        (pasta / rel).write_text(texto, encoding="utf-8")
    git(pasta, "add", "-A")
    git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "inicio")
    return pasta


def controle(pasta):
    return repositorio(pasta, {"docs/pedidos/exemplo.md": PEDIDO, "KANBAN.md": "# Quadro\n"})


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-repo-fora-")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.controle = controle(self.tmp / "controle")
        self.codigo = repositorio(self.tmp / "codigo", {"leia.txt": "código\n"})
        (self.tmp / "home").mkdir()

    def gerar(self, destino, etapa, cobre, *extra, branch="melhoria/x"):
        ramo = ["--branch", branch] if branch else []
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.controle), "brief", "gerar", "--pedido", "exemplo",
                            "--destino", f"forge:{destino}", *ramo, "--etapa", etapa, "--cobre", cobre, *map(str, extra)],
                           capture_output=True, text=True, env=dict(AMBIENTE, HOME=str(self.tmp / "home")), cwd=self.tmp, timeout=120)
        return r.returncode, r.stdout, r.stderr


class ComOCodigoFora(Base):
    def test_codigo_sem_push_nem_clone_e_com_a_forma_local(self):
        rc, saida, erro = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        self.assertNotIn("git push", saida)
        self.assertNotIn("forge-copia clone", saida)
        self.assertNotIn("git ls-remote origin", saida)  # a entrega é o commit local: sem PQ de envio
        self.assertRegex(saida, rf"`git -C {self.codigo} worktree add --no-track -b melhoria/x \S+ refs/heads/develop`")
        self.assertIn("commit local", saida)

    def test_parecer_sem_push_nem_clone(self):
        rc, saida, erro = self.gerar("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        self.assertNotIn("git push", saida)
        self.assertNotIn("forge-copia clone", saida)
        self.assertRegex(saida, rf"`git -C {self.codigo} worktree add --no-track -b melhoria/x-parecer-revisor-exemplo-\S+ \S+ PREENCHER`")
        self.assertIn("commit local", saida)

    def test_sem_branch_sai_sem_copia(self):
        rc, saida, erro = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.codigo, branch=None)
        self.assertEqual(rc, 0, saida + erro)
        self.assertNotIn("worktree add", saida)

    def test_copia_fora_da_forma_de_shell_nao_sai(self):  # o controle com espaço: a cópia sugerida dentro dele não vai ao comando
        self.controle = controle(self.tmp / "con trole")
        rc, saida, erro = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        self.assertNotIn("worktree add", saida)
        self.assertNotIn("forge-copia clone", saida)

    def test_sem_a_opcao_a_saida_traz_clone_e_push(self):
        rc, codigo, erro = self.gerar("dev-exemplo", "codigo", "E1.1")
        self.assertEqual(rc, 0, codigo + erro)
        self.assertIn("forge-copia clone", codigo)
        self.assertIn("git ls-remote origin refs/heads/melhoria/x", codigo)
        self.assertIn("Base-sha: PREENCHER", codigo)  # o controle sem origin: a base não se resolve
        rc, parecer, erro = self.gerar("revisor-exemplo", "review", "E1.2")
        self.assertEqual(rc, 0, parecer + erro)
        self.assertIn("git push origin melhoria/x", parecer)
        self.assertNotIn("worktree add --detach", parecer)


class ShaECommitNoCodigo(Base):
    """E1.2342: as sondas do review (S1) e da segurança (S1, S2) do PR 1511, gravadas como casos."""
    def comando_da_copia(self, saida):
        m = re.search(rf"`(git -C {re.escape(str(self.codigo))} worktree add [^`]+)`", saida)
        self.assertIsNotNone(m, saida)
        return shlex.split(m.group(1))

    def rodar(self, comando):
        subprocess.run(comando, check=True, capture_output=True, env=sem_manutencao(AMBIENTE), timeout=60)
        return Path(comando[-2])

    def test_commit_do_parecer_cai_na_branch_que_o_envio_nomeia(self):  # A1 do review e do QA (sonda S1 do review)
        git(self.codigo, "branch", "melhoria/x")
        git(self.codigo, "worktree", "add", "-q", str(self.tmp / "autor"), "melhoria/x")  # a branch na worktree do autor
        commit(self.tmp / "autor", "recurso.txt")
        rc, saida, erro = self.gerar("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        copia = self.rodar(self.comando_da_copia(saida))
        sha = commit(copia, "parecer.md")
        contem = git(self.codigo, "branch", "--format=%(refname:short)", "--contains", sha).split()
        self.assertEqual(len(contem), 1, contem)
        self.assertRegex(saida, rf"- envio: [^\n]*`{re.escape(contem[0])}`")

    def test_revisar_sha_e_base_sha_saem_do_repositorio_do_codigo(self):  # A1 da segurança (sonda S1)
        git(self.controle, "branch", "melhoria/x")
        commit(self.controle, "outro.txt")
        base = git(self.codigo, "rev-parse", "develop")
        git(self.codigo, "switch", "-q", "--no-track", "-c", "melhoria/x")
        cabeca = commit(self.codigo, "recurso.txt")
        git(self.codigo, "switch", "-q", "develop")
        rc, saida, erro = self.gerar("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        self.assertIn(f"Revisar-sha: {cabeca}", saida)
        self.assertIn(f"Base-sha: {base}", saida)

    def test_tag_homonima_nao_sombreia_a_branch(self):  # A2 da segurança (sonda S2)
        base = git(self.codigo, "rev-parse", "develop")
        git(self.codigo, "tag", "melhoria/x", "develop")
        git(self.codigo, "switch", "-q", "--no-track", "-c", "melhoria/x")
        cabeca = commit(self.codigo, "recurso.txt")
        git(self.codigo, "switch", "-q", "--no-track", "-c", "solta")
        git(self.codigo, "tag", "develop", commit(self.codigo, "fora.txt"))  # a tag da base num commit fora dela
        rc, saida, erro = self.gerar("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        self.assertEqual(rc, 0, saida + erro)
        self.assertEqual(git(self.rodar(self.comando_da_copia(saida)), "rev-parse", "HEAD"), cabeca)
        rc, saida, erro = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.codigo, branch="melhoria/y")
        self.assertEqual(rc, 0, saida + erro)
        self.assertEqual(git(self.rodar(self.comando_da_copia(saida)), "rev-parse", "HEAD"), base)


class PortaoComOCodigoFora(Base):
    """v052 E900.2011 (D1): com o código fora, o portão não recebe pedido de PR, CI nem `pr --previo`, e sim a prova que roda na cópia."""
    PORTOES = ("review", "seguranca", "qa")
    SEM_PR_LA = ("gh pr checks", "--previo", "CI do head", "PR em rascunho", "verde via", "forge-check docs --base")
    DO_PORTAO = ("código em outro repositório, com commit local", "`forge-check docs <caminho do parecer>`")

    def provas(self, destino, etapa, cobre, *extra):
        rc, saida, erro = self.gerar(destino, etapa, cobre, *extra)
        self.assertEqual(rc, 0, saida + erro)
        return saida.partition("## Pronto quando")[2].partition("## Relatório")[0]

    def test_os_tres_portoes_pedem_so_o_que_se_cumpre_la(self):
        for etapa in self.PORTOES:
            with self.subTest(etapa=etapa):
                provas = self.provas("revisor-exemplo", etapa, "E1.2", "--codigo-em", self.codigo)
                for texto in self.SEM_PR_LA:
                    self.assertNotIn(texto, provas)
                for texto in (*self.DO_PORTAO, "não afirme CI verde", "`git log -1 --format=%H`", "segue com todas as exigências"):
                    self.assertIn(texto, provas)

    def test_a_prova_dos_documentos_roda_na_copia(self):  # a cópia não tem origin: o `docs --base` da base reprovava sempre ali
        git(self.codigo, "branch", "melhoria/x")
        sha = git(self.codigo, "rev-parse", "melhoria/x")
        provas = self.provas("revisor-exemplo", "review", "E1.2", "--codigo-em", self.codigo)
        comando = re.search(r"`forge-check (docs [^`]+)`", provas).group(1)
        parecer = self.codigo / "docs" / "reviews" / "exemplo.md"
        parecer.parent.mkdir(parents=True)
        for veredito, esperado in (("aprovado", 0), ("talvez", 1)):
            parecer.write_text(f"---\ntipo: review\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {sha}\nparecer: {veredito}\n"
                               "revisor: tech-lead\ndata: 2026-01-01\n---\n# Review\n\nSem achado.\n", encoding="utf-8")
            args = shlex.split(comando.replace("<caminho do parecer>", "docs/reviews/exemplo.md"))
            r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), *args], capture_output=True, text=True, cwd=self.codigo,
                               env=dict(AMBIENTE, HOME=str(self.tmp / "home")), timeout=120)
            self.assertEqual(r.returncode, esperado, r.stdout + r.stderr)

    def test_sem_a_opcao_o_portao_segue_cobrando_o_ci(self):
        for etapa in self.PORTOES:
            with self.subTest(etapa=etapa):
                provas = self.provas("revisor-exemplo", etapa, "E1.2")
                for texto in ("aprova só com o CI do head", "gh pr checks", "`forge-check docs --base develop`",
                              "`forge-check pr exemplo --previo --base develop`"):
                    self.assertIn(texto, provas)
                for texto in self.DO_PORTAO:
                    self.assertNotIn(texto, provas)
                self.assertEqual("PARECER-LE-O-CI" in provas, etapa != "seguranca")

    def test_o_pedido_que_declara_o_proprio_repositorio_nao_muda_nada(self):
        antes = self.gerar("revisor-exemplo", "review", "E1.2")
        pedido = self.controle / "docs" / "pedidos" / "exemplo.md"
        pedido.write_text(PEDIDO.replace("## Escopo", f"Repositório de código: {self.controle}\n\n## Escopo"), encoding="utf-8")
        self.assertEqual(self.gerar("revisor-exemplo", "review", "E1.2")[:2], antes[:2])

    def test_o_brief_de_codigo_nao_recebe_a_prova_do_portao(self):
        for extra in ((), ("--codigo-em", self.codigo)):
            with self.subTest(extra=extra):
                provas = self.provas("dev-exemplo", "codigo", "E1.1", *extra)
                for texto in (*self.DO_PORTAO, "forge-check docs", "--previo"):
                    self.assertNotIn(texto, provas)


class Recusa(Base):
    def test_pasta_que_nao_e_repositorio_recusa(self):
        pasta = self.tmp / "solta"
        pasta.mkdir()
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", pasta)
        self.assertEqual(rc, 1)
        self.assertIn("--codigo-em", saida)
        self.assertNotIn("## Entregar", saida)

    def test_o_cwd_fora_de_repositorio_recusa(self):  # o git falha e o topo vazio, lido como o cwd, empataria com ele
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.tmp)
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é o topo", saida)

    def test_subpasta_do_repositorio_recusa(self):
        (self.codigo / "sub").mkdir()
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.codigo / "sub")
        self.assertEqual(rc, 1, saida)

    def test_o_proprio_repositorio_de_controle_recusa(self):
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.controle)
        self.assertEqual(rc, 1)
        self.assertIn("controle", saida)

    def test_worktree_do_repositorio_de_controle_recusa(self):
        outra = self.tmp / "wt-controle"
        git(self.controle, "worktree", "add", "-q", "--detach", str(outra))
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", outra)
        self.assertEqual(rc, 1, saida)

    def test_caminho_relativo_recusa_mesmo_sendo_repositorio(self):
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", "codigo")  # o cwd é a pasta do `codigo`
        self.assertEqual(rc, 1, saida)
        self.assertIn("caminho absoluto", saida)

    def test_caminho_fora_da_forma_de_shell_recusa(self):
        espaco = repositorio(self.tmp / "co digo", {"leia.txt": "x\n"})
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", espaco)
        self.assertEqual(rc, 1, saida)
        self.assertIn("caminho absoluto", saida)

    def test_pasta_inexistente_recusa(self):
        rc, saida, _ = self.gerar("dev-exemplo", "codigo", "E1.1", "--codigo-em", self.tmp / "nao-existe")
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é o topo", saida)


if __name__ == "__main__":
    unittest.main()
