"""F-2 parte 2 (REPO-CODIGO-SEGUNDO-REPO-FERRAMENTAS): a linha `Repositório de código: <caminho>` do pedido liga o
`resolver_repo` (bin/forge_repo_codigo.py) ao `brief selar`/`brief gerar`, ao `proximo` e ao `entrega`.

Projeto de dois repositórios: o de controle guarda pedidos e briefs (com a develop dele, de outro histórico) e o do código guarda a
branch. Com a linha, Revisar-sha, Base-sha, desde, head e a busca da branch publicada saem do repositório do código (a base pelo
`origin` dele); sem a linha, nada muda; caminho que não é repositório git recusa (rc 3). Sem rede: os `origin` são repositórios nus locais."""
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
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = RAIZ / "bin" / "forge-check"
fc = SourceFileLoader("forge_check_repo_codigo_ferramentas", str(FORGE_CHECK)).load_module()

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
BRIEF = "docs/briefs/exemplo-tech-lead-1.md"


class DoisRepositorios(unittest.TestCase):
    """`controle` (pedidos e briefs; develop própria, publicada) e `codigo` (develop e `melhoria/x` publicadas no origin dele)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-repo-codigo-")).resolve()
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

    def declarar(self, linha):
        (self.controle / "docs/pedidos/exemplo.md").write_text(PEDIDO.format(linha=linha), encoding="utf-8")

    def rodar(self, *args, raiz=None):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(raiz or self.controle), *map(str, args)],
                           capture_output=True, text=True, env=self.env, cwd=self.tmp, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def gerar(self, *extra):
        return self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x",
                          "--etapa", "review", "--cobre", "E1.2", *extra)

    def brief_gravado(self):
        rc, saida = self.gerar("--gravar")
        self.assertEqual(rc, 0, saida)
        return self.controle / BRIEF

    def cabecalho(self, campo):
        return re.search(rf"\b{campo}:\s*(\S+)", (self.controle / BRIEF).read_text(encoding="utf-8")).group(1)


class Selar(DoisRepositorios):
    def test_sem_selar_corrige_base_e_revisar_pelo_repositorio_do_codigo(self):
        arq = self.brief_gravado()
        texto = arq.read_text(encoding="utf-8")
        texto = re.sub(r"Base-sha: \S+", f"Base-sha: {self.do_controle}", texto)  # o que o gerador de antes gravava
        texto = re.sub(r"Revisar-sha: \S+", f"Revisar-sha: {self.do_controle}", texto)
        arq.write_text(texto, encoding="utf-8")
        rc, saida = self.rodar("brief", "selar", "--sem-selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.cabecalho("Base-sha"), self.base, saida)
        self.assertEqual(self.cabecalho("Revisar-sha"), self.head, saida)
        self.assertNotIn("não calculei o sha a revisar", saida)

    def test_selar_sem_as_tres_reprovas_do_segundo_repositorio(self):
        self.brief_gravado()
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertNotIn("não calculei o sha a revisar", saida)
        self.assertNotIn("não está na branch", saida)
        self.assertNotIn("só existe na worktree", saida)
        self.assertNotRegex(saida, r"aviso: commit: .* só existe local")
        self.assertIn(f"Revisar-sha: {self.head}", (self.controle / BRIEF).read_text(encoding="utf-8"))

    def brief_completo(self):
        """O brief de review que o `brief gerar` monta, completado como o Jarvis faria."""
        (self.controle / "docs/economia-de-tokens.md").write_text("# economia\n", encoding="utf-8")
        arq = self.brief_gravado()
        texto = arq.read_text(encoding="utf-8").split("\n", 1)[1]  # sem o comentário do gerador
        texto = texto.replace("- PREENCHER: o que esta etapa entrega, cada item citando o ID do pedido\n", "- o parecer de review de X (E1.2)\n")
        texto = texto.replace("\n## Entregar\n", "\n## Objetivo\nRevisar X (E1).\n\n## Entregar\n", 1)
        texto = texto[:texto.index("## Marca de corte")] + texto[texto.index("## Pronto quando"):]
        texto = re.sub(r"^- PQ-N \(cmd\): `<comando>`.*\n", "- PQ-1 (cmd): `git rev-parse HEAD` · espera: rc=0\n", texto, flags=re.M)
        texto = re.sub(r"^- PQ-N \(arquivo\).*\n", "", texto, flags=re.M)
        texto = texto.replace("- PQ-N (cmd): `forge-check docs", "- PQ-2 (cmd): `forge-check docs")
        arq.write_text(texto.replace("- PQ-N (cmd): `forge-check pr", "- PQ-3 (cmd): `forge-check pr"), encoding="utf-8")
        return arq

    def test_brief_completo_sela(self):  # o caso de 15/12: o mesmo brief reprovava sempre
        self.brief_completo()
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 0, saida)
        self.assertIn("resultado: selado", saida)
        self.assertIn(f"Revisar-sha: {self.head}", saida)
        self.assertIn(f"Base-sha: {self.base}", (self.controle / BRIEF).read_text(encoding="utf-8"))

    def test_brief_completo_sem_a_linha_reprova_como_antes(self):
        self.brief_completo()
        self.declarar("")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 1, saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)

    def test_sha_do_controle_citado_reprova_sem_a_marca(self):  # a citação é lida no código; o controle é o "outro repositório"
        arq = self.brief_completo()
        texto = arq.read_text(encoding="utf-8").replace("- o parecer de review de X (E1.2)\n",
                                                        f"- o parecer de review de X (E1.2), depois de {self.do_controle[:12]}\n")
        arq.write_text(texto, encoding="utf-8")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"citação: sha {self.do_controle[:7]} não existe ou não está na base nem na branch", saida)
        arq.write_text(texto.replace(self.do_controle[:12], f"{self.do_controle[:12]} (outro repositório)"), encoding="utf-8")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 0, saida)

    def test_branch_so_local_no_codigo_reprova_como_antes(self):  # a recusa do M1 vale no repositório do código
        self.brief_gravado()
        self.git(self.codigo, "switch", "-q", "melhoria/x")
        self.commit(self.codigo, "sem-envio.txt")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertNotEqual(rc, 0, saida)
        self.assertRegex(saida, r"commit: o head \w+ de melhoria/x só existe na worktree \(origin/melhoria/x atrás\)")

    def test_base_sha_fora_da_branch_do_codigo_reprova_como_antes(self):  # BRIEF-BASE-ATUAL, P5, no repositório do código
        arq = self.brief_gravado()
        self.git(self.codigo, "switch", "-q", "develop")
        fora = self.commit(self.codigo, "outro.txt")
        mesmo = self.git(self.codigo, "rev-parse", "develop")
        self.assertEqual(fora, mesmo)
        lido = fc.aviso_de_base_sha(self.controle, arq.read_text(encoding="utf-8").replace(f"Base-sha: {self.base}", f"Base-sha: {fora}"),
                                    self.codigo)
        self.assertEqual(len(lido), 1, lido)
        self.assertIn(f"base: Base-sha {fora[:7]} não está na branch melhoria/x", lido[0][0])
        self.assertTrue(lido[0][1])

    def test_branch_nova_com_base_sha_do_controle_reprova(self):  # P5 pela origin/develop do código, branch ainda inexistente
        texto = (self.brief_gravado().read_text(encoding="utf-8").replace("Branch: melhoria/x", "Branch: melhoria/nova")
                 .replace(f"Base-sha: {self.base}", f"Base-sha: {self.do_controle}"))
        lido = fc.aviso_de_base_sha(self.controle, texto, self.codigo)
        self.assertEqual(lido, [(f"base: Base-sha {self.do_controle[:7]} não está em origin/develop; gere o brief de novo "
                                 "(BRIEF-BASE-ATUAL, P5)", True)])
        self.assertEqual(fc.aviso_de_base_sha(self.controle, texto.replace(f"Base-sha: {self.do_controle}", f"Base-sha: {self.base}"),
                                              self.codigo), [])

    def test_sem_a_linha_nada_muda(self):  # o git segue o da raiz: a branch do código não existe nela
        self.brief_gravado()
        self.declarar("")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertNotEqual(rc, 0, saida)
        self.assertIn("base: não calculei o sha a revisar da branch \"melhoria/x\" (Revisar-sha, AQ-5)", saida)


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


class Proximo(DoisRepositorios):
    def test_head_da_branch_vem_do_codigo(self):
        self.brief_gravado()
        rc, saida = self.rodar("proximo", "exemplo")
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"proximo: branch melhoria/x · head {self.head[:7]}", saida)

    def test_sem_a_linha_o_head_nao_se_le(self):
        self.brief_gravado()
        self.declarar("")
        rc, saida = self.rodar("proximo", "exemplo")
        self.assertEqual(rc, 0, saida)
        self.assertRegex(saida, r"proximo: branch melhoria/x\n")


class Entrega(DoisRepositorios):
    def entrega(self):
        return self.rodar("entrega", "exemplo", "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base, "--etapa", "codigo")

    def test_intervalo_no_repositorio_do_codigo(self):
        rc, saida = self.entrega()
        self.assertNotIn("ref ilegível", saida)
        self.assertIn(f"{self.base[:7]}", saida)
        self.assertIn("recurso.txt", saida)

    def test_sem_a_linha_ref_ilegivel_como_antes(self):
        self.declarar("")
        rc, saida = self.entrega()
        self.assertEqual(rc, 2, saida)
        self.assertIn("ref ilegível", saida)

    def test_pedido_homonimo_no_codigo_recusa(self):  # a troca de raiz nunca lê outro pedido
        (self.codigo / "docs/pedidos").mkdir(parents=True)
        (self.codigo / "docs/pedidos/exemplo.md").write_text(PEDIDO.format(linha=""), encoding="utf-8")
        rc, saida = self.entrega()
        self.assertEqual(rc, 2, saida)
        self.assertIn("o pedido lido seria outro (falha fechada)", saida)


class Recusa(DoisRepositorios):
    """Falha fechada: o caminho declarado que não é repositório git recusa com rc 3 em todo comando ligado."""

    def setUp(self):
        super().setUp()
        self.brief_gravado()
        (self.tmp / "pasta-comum").mkdir()
        self.declarar(f"\nRepositório de código: {self.tmp / 'pasta-comum'}\n")

    def test_todos_os_comandos(self):
        for args in (("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF),
                     ("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x", "--etapa", "review"),
                     ("proximo", "exemplo"),
                     ("entrega", "exemplo", "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base, "--etapa", "codigo"),
                     ("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo", "--so-leitura")):
            with self.subTest(args=args[:2]):
                rc, saida = self.rodar(*args)
                self.assertEqual(rc, 3, saida)
                self.assertIn("não é repositório git", saida)

    def test_linhas_divergentes_recusam_com_rc_2(self):
        self.declarar(f"\nRepositório de código: {self.codigo}\nRepositório de código: {self.controle}\n")
        rc, saida = self.rodar("brief", "selar", "--pedido", "exemplo", "--arquivo", BRIEF)
        self.assertEqual(rc, 2, saida)
        self.assertIn("divergentes", saida)


class MesmoRepositorio(DoisRepositorios):
    def test_worktree_do_codigo_e_o_mesmo_repositorio(self):  # a cópia do autor fica com o HEAD dela, sem troca
        copia = self.tmp / "copia"
        self.git(self.codigo, "worktree", "add", "-q", str(copia), "melhoria/x")
        self.assertTrue(fc.mesmo_repositorio(copia, self.codigo))
        self.assertFalse(fc.mesmo_repositorio(self.controle, self.codigo))
        self.assertFalse(fc.mesmo_repositorio(self.tmp / "nao-existe", self.codigo))


if __name__ == "__main__":
    unittest.main()
