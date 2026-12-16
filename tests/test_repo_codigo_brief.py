"""v049 E1.2453 (origem: PR 1546, F-2 parte 2): sem `--codigo-em`, o `brief gerar` toma a linha `Repositório de código: <caminho>`
do pedido como a opção, e o repositório de código aparece no brief gerado.

Projeto de dois repositórios: o de controle guarda pedidos e briefs (com a develop dele, de outro histórico) e o do código guarda a
branch. Com a linha, Base-sha, Revisar-sha e a linha da cópia saem do repositório do código, sem clone nem push; sem a linha, nada
muda; caminho que não é repositório git recusa (rc 3) e linhas divergentes recusam (rc 2). Sem rede: os `origin` são repositórios
nus locais."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
fc = SourceFileLoader("forge_check_repo_codigo_brief", str(FORGE_CHECK)).load_module()

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO
{linha}
## Escopo
- E1. Fazer o recurso X · `confirmado`

## Etapas
- E1.1 (node-backend): implementação do recurso X.
- E1.2 (tech-lead): review do recurso X.

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01 10:00): "regra geral A".

## Histórico
- 2026-01-01 09:00: aberto
"""


class DoisRepositorios(unittest.TestCase):
    """`controle` (pedidos e briefs; develop própria, publicada) e `codigo` (develop e `melhoria/x` publicadas no origin dele)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-repo-codigo-brief-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "home").mkdir()
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}
                                  | {"HOME": str(self.tmp / "home"), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        self.codigo = self.repositorio("codigo", {"leia.txt": "código\n"})
        self.base = self.git(self.codigo, "rev-parse", "develop")
        self.git(self.codigo, "switch", "-q", "--no-track", "-c", "melhoria/x")
        self.head = self.commit(self.codigo, "recurso.txt")
        self.git(self.codigo, "push", "-q", "origin", "melhoria/x:refs/heads/melhoria/x")
        self.git(self.codigo, "fetch", "-q", "origin")
        self.git(self.codigo, "switch", "-q", "develop")
        self.controle = self.repositorio("controle", {"docs/pedidos/exemplo.md": PEDIDO.format(linha=f"\nRepositório de código: {self.codigo}\n"),
                                                      "KANBAN.md": "# Quadro\n"})
        self.commit(self.controle, "servidor.txt")  # a develop do controle anda: outro histórico, outro sha
        self.git(self.controle, "push", "-q", "origin", "develop:refs/heads/develop")
        self.git(self.controle, "fetch", "-q", "origin")
        self.do_controle = self.git(self.controle, "rev-parse", "develop")

    def git(self, pasta, *args):
        r = subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commit(self, pasta, nome):
        (pasta / nome).write_text(nome + "\n", encoding="utf-8")
        self.git(pasta, "add", nome)
        self.git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", nome)
        return self.git(pasta, "rev-parse", "HEAD")

    def repositorio(self, nome, arquivos):
        pasta = self.tmp / nome
        self.git(self.tmp, "init", "-q", "--bare", f"{nome}-origem.git")
        remoto_sem_manutencao(self.tmp / f"{nome}-origem.git")
        self.git(self.tmp, "init", "-q", "-b", "develop", nome)
        for rel, texto in arquivos.items():
            (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
            (pasta / rel).write_text(texto, encoding="utf-8")
        self.git(pasta, "add", "-A")
        self.git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "inicio")
        self.git(pasta, "remote", "add", "origin", str(self.tmp / f"{nome}-origem.git"))
        self.git(pasta, "push", "-q", "origin", "develop:refs/heads/develop")
        self.git(pasta, "fetch", "-q", "origin")
        return pasta

    def declarar(self, linha, raiz=None):
        (Path(raiz or self.controle) / "docs/pedidos/exemplo.md").write_text(PEDIDO.format(linha=linha), encoding="utf-8")

    def gerar(self, raiz=None):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(raiz or self.controle), "brief", "gerar", "--pedido",
                            "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x", "--etapa", "review", "--cobre", "E1.2"],
                           capture_output=True, text=True, env=self.env, cwd=self.tmp, timeout=300)
        return r.returncode, r.stdout + r.stderr


class Gerar(DoisRepositorios):
    def test_a_linha_do_pedido_vale_o_codigo_em(self):  # sem push nem clone, com os shas do código
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("git push", saida)
        self.assertNotIn("forge-copia clone", saida)
        self.assertIn(f"git -C {self.codigo} worktree add", saida)
        self.assertIn(f"Base-sha: {self.base}", saida)
        self.assertIn(f"Revisar-sha: {self.head}", saida)

    def test_sem_a_linha_a_saida_traz_clone_e_push(self):
        self.declarar("")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertIn("forge-copia clone", saida)
        self.assertIn("git push origin melhoria/x", saida)
        self.assertIn(f"Base-sha: {self.do_controle}", saida)

    def test_a_linha_que_aponta_o_proprio_controle_nao_muda_nada(self):
        self.declarar(f"\nRepositório de código: {self.controle}\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertIn("forge-copia clone", saida)
        self.assertNotIn("worktree add", saida)

    def test_caminho_que_nao_e_git_recusa_com_rc_3(self):  # falha fechada: nunca o git do controle por suposição
        (self.tmp / "pasta-comum").mkdir()
        self.declarar(f"\nRepositório de código: {self.tmp / 'pasta-comum'}\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 3, saida)
        self.assertIn("não é repositório git", saida)
        self.assertNotIn("Base-sha", saida)

    def test_linhas_divergentes_recusam_com_rc_2(self):
        self.declarar(f"\nRepositório de código: {self.codigo}\nRepositório de código: {self.controle}\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 2, saida)
        self.assertIn("divergentes", saida)
        self.assertNotIn("Base-sha", saida)


class MesmoRepositorio(DoisRepositorios):
    def test_worktree_do_codigo_e_o_mesmo_repositorio(self):
        copia = self.tmp / "copia"
        self.git(self.codigo, "worktree", "add", "-q", str(copia), "melhoria/x")
        self.assertTrue(fc.mesmo_repositorio(copia, self.codigo))
        self.assertFalse(fc.mesmo_repositorio(self.controle, self.codigo))
        self.assertFalse(fc.mesmo_repositorio(self.tmp / "nao-existe", self.codigo))
        self.assertFalse(fc.mesmo_repositorio(self.tmp / "nao-existe", self.tmp / "outra-nao-existe"))  # dois gits que falham
        self.assertTrue(fc.mesmo_repositorio(self.tmp / "nao-existe", self.tmp / "nao-existe"))  # a mesma pasta, sem git

    def test_raiz_fora_do_git_sem_a_linha_nao_vira_codigo_em(self):  # o caso das fixtures sem git: nada muda
        raiz = self.tmp / "sem-git"
        (raiz / "docs/pedidos").mkdir(parents=True)
        self.declarar("", raiz=raiz)
        rc, saida = self.gerar(raiz=raiz)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("recusado", saida)
        self.assertNotIn("worktree add", saida)

    def test_a_worktree_do_codigo_como_raiz_nao_vira_codigo_em(self):  # a linha aponta o repositório da própria raiz
        copia = self.tmp / "copia"
        self.git(self.codigo, "worktree", "add", "-q", str(copia), "melhoria/x")
        (copia / "docs/pedidos").mkdir(parents=True)
        self.declarar(f"\nRepositório de código: {self.codigo}\n", raiz=copia)
        rc, saida = self.gerar(raiz=copia)
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("worktree add", saida)
        self.assertNotIn("recusado", saida)


if __name__ == "__main__":
    unittest.main()
