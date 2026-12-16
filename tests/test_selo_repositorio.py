"""v049 E1.2479 (issue 1524, REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS): o `brief gerar --codigo-em` grava `Repositório: <caminho>` no
cabeçalho do brief e o `brief selar` calcula Base-sha e Revisar-sha nele, validado por `repositorio_do_codigo`. Antes, o selo usava a
raiz (o repositório de controle) e o brief de review de uma branch só do repositório do código reprovava `base: não calculei o sha a
revisar`. Sem a linha, nada muda; caminho que não é topo git, ou é o próprio controle, reprova; tag homônima não sombreia a branch.
Sem rede: `selar --sem-selar` só recalcula os campos derivados."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
fc = SourceFileLoader("forge_check_selo_repositorio", str(FORGE_CHECK)).load_module()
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
ZEROS = "0" * 40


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


class Base(unittest.TestCase):
    """`controle` guarda pedido e briefs; `codigo` tem a develop e a `melhoria/x` (só nele), sem remoto."""

    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-selo-repo-")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "home").mkdir()
        self.controle = repositorio(self.tmp / "controle", {"docs/pedidos/exemplo.md": PEDIDO, "KANBAN.md": "# Quadro\n"})
        (self.controle / "docs/briefs").mkdir()
        self.codigo = repositorio(self.tmp / "codigo", {"leia.txt": "código\n"})
        self.base = git(self.codigo, "rev-parse", "develop")
        git(self.codigo, "switch", "-q", "--no-track", "-c", "melhoria/x")
        self.head = commit(self.codigo, "recurso.txt")
        git(self.codigo, "switch", "-q", "develop")
        self.brief = self.controle / "docs/briefs/exemplo-revisor.md"

    def forge_check(self, *args):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.controle), *map(str, args)], capture_output=True,
                           text=True, env=dict(AMBIENTE, HOME=str(self.tmp / "home")), cwd=self.tmp, timeout=120)
        return r.returncode, r.stdout + r.stderr

    def gerar(self, *extra, destino="revisor-exemplo", etapa="review", cobre="E1.2"):
        rc, saida = self.forge_check("brief", "gerar", "--pedido", "exemplo", "--destino", f"forge:{destino}", "--branch", "melhoria/x",
                                     "--etapa", etapa, "--cobre", cobre, *extra)
        self.assertEqual(rc, 0, saida)
        texto = saida[saida.index("<!--"):]
        self.brief.write_text(texto, encoding="utf-8")
        return texto

    def selar(self):
        return self.forge_check("brief", "selar", "--sem-selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def trocar(self, de, para):
        texto = self.brief.read_text(encoding="utf-8")
        self.assertIn(de, texto)
        self.brief.write_text(texto.replace(de, para, 1), encoding="utf-8")

    def cabecalho(self, campo):
        m = re.search(rf"\b{campo}: (\S+)", self.brief.read_text(encoding="utf-8"))
        return m and m.group(1)


class ShasNoRepositorioDoCodigo(Base):
    def test_gerar_grava_a_linha_e_o_selo_fica_em_dia(self):  # o caso da issue 1524: antes, `não calculei o sha a revisar`
        self.gerar("--codigo-em", self.codigo)
        self.assertEqual(self.cabecalho("Repositório"), str(self.codigo))
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("não calculei", saida)
        self.assertIn("em dia", saida)

    def test_o_selo_recalcula_os_dois_shas_no_codigo(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Base-sha: {self.base}", f"Base-sha: {ZEROS}")
        git(self.codigo, "switch", "-q", "melhoria/x")
        novo = commit(self.codigo, "mais.txt")
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.cabecalho("Base-sha"), self.base)
        self.assertEqual(self.cabecalho("Revisar-sha"), novo)

    def test_tag_homonima_nao_sombreia_a_branch_nem_a_base(self):  # E1.2342: `refs/heads/`, nunca a ref solta
        self.gerar("--codigo-em", self.codigo)
        git(self.codigo, "tag", "melhoria/x", self.base)
        git(self.codigo, "switch", "-q", "--no-track", "-c", "solta")
        git(self.codigo, "tag", "develop", commit(self.codigo, "fora.txt"))
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.cabecalho("Revisar-sha"), self.head)
        self.assertEqual(self.cabecalho("Base-sha"), self.base)

    def test_a_linha_fora_do_cabecalho_nao_vale(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}\n", "")
        self.trocar("## Entregar\n", f"## Entregar\nRepositório: {self.codigo}\n")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não calculei o sha a revisar", saida)


class SemALinha(Base):
    def test_sem_a_linha_o_selo_segue_na_raiz(self):  # origin/<base> do controle, nunca a develop local dele
        remota = git(self.controle, "rev-parse", "develop")
        git(self.controle, "update-ref", "refs/remotes/origin/develop", remota)
        commit(self.controle, "servidor.txt")
        texto = self.gerar(destino="dev-exemplo", etapa="codigo", cobre="E1.1")
        self.assertNotIn("Repositório:", texto)
        rc, saida = self.selar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("corrigido: Base-sha", saida)
        self.assertEqual(self.cabecalho("Base-sha"), remota)

    def test_review_sem_a_linha_reprova_como_antes(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}\n", "")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não calculei o sha a revisar", saida)


class Recusa(Base):
    def reprova(self, valor):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {valor}")
        antes = self.brief.read_text(encoding="utf-8")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertRegex(saida, r"(?m)^base: .*`Repositório:`")
        self.assertEqual(self.brief.read_text(encoding="utf-8"), antes)  # nada se corrige com o repositório inválido

    def test_o_proprio_controle_reprova(self):
        self.reprova(self.controle)

    def test_worktree_do_controle_reprova(self):
        outra = self.tmp / "wt-controle"
        git(self.controle, "worktree", "add", "-q", "--detach", str(outra))
        self.reprova(outra)

    def test_pasta_sem_git_reprova(self):
        (self.tmp / "solta").mkdir()
        self.reprova(self.tmp / "solta")

    def test_subpasta_reprova(self):
        (self.codigo / "sub").mkdir()
        self.reprova(self.codigo / "sub")

    def test_caminho_relativo_reprova(self):
        self.reprova("codigo")

    def test_linhas_divergentes_reprovam(self):
        outro = repositorio(self.tmp / "outro", {"leia.txt": "x\n"})
        self.reprova(f"{self.codigo}\nRepositório: {outro}")


class SeloCompleto(Base):
    """Sem `--sem-selar`: as checagens do `forge-check brief` (o `aviso_de_base_sha`) leem o mesmo repositório. O brief gerado ainda
    tem PREENCHER e reprova por isso; aqui só contam as linhas `base:`."""

    def selar_completo(self):
        return self.forge_check("brief", "selar", "--pedido", "exemplo", "--arquivo", f"docs/briefs/{self.brief.name}")

    def test_base_sha_do_codigo_nao_reprova_na_checagem(self):
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        self.gerar("--codigo-em", self.codigo)
        _, saida = self.selar_completo()
        self.assertIn("PREENCHER", saida)  # a checagem rodou
        self.assertNotRegex(saida, r"(?m)^base: ")

    def test_caminho_invalido_reprova_uma_vez(self):
        self.gerar("--codigo-em", self.codigo)
        self.trocar(f"Repositório: {self.codigo}", f"Repositório: {self.controle}")
        rc, saida = self.selar_completo()
        self.assertEqual(rc, 1, saida)
        self.assertEqual(saida.count("a linha `Repositório:` não vale"), 1, saida)


class DaFuncao(Base):
    """`aviso_de_base_sha` (a checagem do `forge-check brief`) e a volta do `base_sha_esperado`, chamadas direto."""

    def cabeca(self, branch, sha, repo):
        return f"Pedido: exemplo\nBranch: {branch}   Base: develop   Base-sha: {sha}\nRepositório: {repo}\n\n## Entregar\n"

    def test_aviso_le_a_base_no_codigo(self):  # a branch ainda não existe: a base do código, nunca a origin/develop do controle
        git(self.controle, "update-ref", "refs/remotes/origin/develop", commit(self.controle, "servidor.txt"))
        self.assertEqual(fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/y", self.base, self.codigo)), [])
        reprova = fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/y", self.head, self.codigo))
        self.assertEqual(len(reprova), 1, reprova)
        self.assertIn("não está em refs/heads/develop", reprova[0][0])

    def test_aviso_reprova_o_repositorio_invalido(self):
        reprova = fc.aviso_de_base_sha(str(self.controle), self.cabeca("melhoria/x", self.base, self.controle))
        self.assertEqual(len(reprova), 1, reprova)
        self.assertIn("a linha `Repositório:` não vale", reprova[0][0])

    def test_a_volta_mantem_o_base_sha_anterior_do_codigo(self):  # P5: o anterior, ancestral do head no código, vence
        anterior = self.controle / "docs/briefs/anterior.md"
        anterior.write_text(self.cabeca("melhoria/x", self.head, self.codigo), encoding="utf-8")
        digest = fc.hashlib.sha256(anterior.read_bytes()).hexdigest()
        texto = f"Volta-de: docs/briefs/anterior.md sha256 {digest}\n" + self.cabeca("melhoria/x", ZEROS, self.codigo)
        self.assertEqual(fc.base_sha_esperado(str(self.controle), texto, "develop", "melhoria/x", str(self.codigo), "refs/heads/"),
                         self.head)


if __name__ == "__main__":
    unittest.main()
