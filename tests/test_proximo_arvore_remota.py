"""E1.467 (v049): testes do PR 1 do desenho `PROXIMO-LE-SO-ARVORE-LOCAL` (docs/arquitetura/v049-proximo-le-so-arvore-local.md): com `--etapa`,
o `forge-check proximo` diz a branch DA ETAPA (o `[branch melhoria/…]` do texto, senão o `Branch:` do brief selado com `Cobre:` igual) e o
head do origin (`ls-remote`), com `(não conferido no origin)` quando o origin não responde; sem `--etapa` e com várias branches, `várias (<n>)`.
Os testes de correção caem na base e passam com o PR 1; os controles passam nos dois lados. Arquivo novo, sem tocar nos testes de `test_proximo`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from gh_falso import com_gh_falso  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = str(RAIZ / "bin" / "forge-check")
AMBIENTE = sem_manutencao({**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
SELO = "a" * 64

PEDIDO = """# Pedido p1

## Escopo
- E1. Fazer o recurso · `confirmado`

## Etapas
- E1.1 (forge:dev-exemplo): primeira {marca1}
- E1.2 (forge:security-engineer): segunda {marca2}
- E1.455 (forge:qa-engineer): testes vermelhos

## Histórico
-2026-10-19 10:00: aberto
{historico}"""


def brief(nome, branch, cobre):
    return (f"Agente destino: forge:dev-exemplo\nPedido: p1\nBranch: {branch}   Base: develop\nEtapa: codigo   Cobre: {cobre}\n\n## Objetivo\nx\n"), f"docs/briefs/{nome}.md"


class ProximoArvoreRemota(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-arvore-remota-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.origin = self.tmp / "origin.git"
        self.repo = self.tmp / "repo"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(self.origin)], check=True, capture_output=True, env=AMBIENTE)
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.repo)], check=True, capture_output=True, env=AMBIENTE)
        self.git("remote", "add", "origin", str(self.origin))
        self.pedido()
        self.commitar("base")
        self.git("push", "-q", "origin", "develop")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True, text=True, env=AMBIENTE).stdout.strip()

    def gravar(self, rel, texto):
        arq = self.repo / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def pedido(self, marca1="", marca2="", historico=""):
        self.gravar("docs/pedidos/p1.md", PEDIDO.format(marca1=marca1, marca2=marca2, historico=historico))

    def commitar(self, mensagem):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", mensagem)
        return self.git("rev-parse", "HEAD")

    def branch_com_commit(self, nome, arquivo):
        """Cria `nome` a partir da develop, com um commit; volta à develop; devolve o sha."""
        self.git("switch", "-q", "develop")
        self.git("switch", "-q", "--no-track", "-c", nome)
        self.gravar(arquivo, f"{nome}\n")
        sha = self.commitar(f"entrega {nome}")
        self.git("switch", "-q", "develop")
        return sha

    def selar(self, *briefs):
        """Grava cada `(texto, caminho)` e devolve as linhas de selo do Histórico (`brief selado <caminho> <sha256>`)."""
        for texto, caminho in briefs:
            self.gravar(caminho, texto)
        return "".join(f"-2026-10-19 11:00: brief selado {caminho} {SELO}\n" for _, caminho in briefs)

    def proximo(self, *extra):
        r = subprocess.run([sys.executable, "-I", FORGE_CHECK, "--raiz", str(self.repo), "proximo", "p1", *extra], capture_output=True, text=True,
                           env=com_gh_falso(dict(AMBIENTE, HOME=str(self.tmp / "home"))), timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout.splitlines()

    def linha_da_branch(self, linhas):
        achadas = [l for l in linhas if l.startswith("proximo: branch")]
        self.assertEqual(len(achadas), 1, linhas)
        return achadas[0]

    def duas_branches_com_etapa_no_texto(self):
        """E1.1 com `[branch melhoria/um]` e E1.2 com `[branch melhoria/dois]` no texto; as duas no origin. Devolve (sha de um, sha de dois)."""
        um, dois = self.branch_com_commit("melhoria/um", "um.txt"), self.branch_com_commit("melhoria/dois", "dois.txt")
        self.pedido(marca1="[branch melhoria/um]", marca2="[branch melhoria/dois]")
        self.commitar("pedido com as branches")
        self.git("push", "-q", "origin", "develop", "melhoria/um", "melhoria/dois")
        return um, dois

    # --- correção: caem antes do PR 1 e passam depois ---

    def test_branch_da_etapa_pelo_texto_com_duas_branches_no_pedido(self):
        um, dois = self.duas_branches_com_etapa_no_texto()
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.1")), f"proximo: branch melhoria/um · head {um[:7]}")
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.2")), f"proximo: branch melhoria/dois · head {dois[:7]}")

    def test_branch_da_etapa_pelo_brief_selado_com_cobre_igual_sem_marca_no_texto(self):
        um, dois = self.branch_com_commit("melhoria/um", "um.txt"), self.branch_com_commit("melhoria/dois", "dois.txt")
        selos = self.selar(brief("p1-dev-1", "melhoria/um", "E1.1"), brief("p1-dev-2", "melhoria/dois", "E1.2"))
        self.pedido(historico=selos)
        self.commitar("briefs")
        self.git("push", "-q", "origin", "develop", "melhoria/um", "melhoria/dois")
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.1")), f"proximo: branch melhoria/um · head {um[:7]}")
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.2")), f"proximo: branch melhoria/dois · head {dois[:7]}")

    def test_branch_da_etapa_tem_o_head_do_origin_quando_o_ref_local_esta_atras(self):
        um, _ = self.duas_branches_com_etapa_no_texto()
        self.git("switch", "-q", "melhoria/um")
        novo = self.commitar("segundo commit da um")
        self.git("push", "-q", "origin", "melhoria/um")
        self.git("reset", "-q", "--hard", um)  # o ref local volta atrás; o origin (repo nu) segue à frente
        self.git("switch", "-q", "develop")
        self.assertNotEqual(um, novo)
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.1")), f"proximo: branch melhoria/um · head {novo[:7]}")

    def test_branch_da_etapa_com_origin_fora_do_ar_cai_no_ref_local_e_diz_nao_conferido(self):
        um, _ = self.duas_branches_com_etapa_no_texto()
        self.git("remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))  # o ls-remote falha
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
        self.assertTrue(linha.startswith(f"proximo: branch melhoria/um · head {um[:7]}"), linha)
        self.assertIn("não conferido no origin", linha)

    def test_sem_etapa_com_duas_branches_diz_varias_e_aponta_a_etapa(self):
        self.duas_branches_com_etapa_no_texto()
        linha = self.linha_da_branch(self.proximo())
        self.assertEqual(linha, "proximo: branch: várias (2); --etapa <id> mostra a da etapa")
        self.assertNotIn("nenhum brief", linha)

    def test_caso_de_hoje_etapa_com_brief_de_branch_unico_nao_cai_em_nao_verificavel_nem_no_passo_de_outra_etapa(self):
        """O visto hoje: `proximo v049 --etapa E1.455` devolvia o passo da E1.2 (aberta, outra) e a branch `não verificável`, apesar de o
        brief da E1.455 ter `Branch:` único; o pedido tem briefs de outras branches, o que desfazia a união."""
        qa, _ = self.branch_com_commit("melhoria/qa-vermelhos", "qa.txt"), self.branch_com_commit("melhoria/outra", "outra.txt")
        selos = self.selar(brief("p1-qa-engineer-103", "melhoria/qa-vermelhos", "E1.455"), brief("p1-dev-9", "melhoria/outra", "E1.1"))
        self.pedido(historico=selos + "-2026-10-19 12:00: E1.455 delegada ao forge:qa-engineer\n")
        self.commitar("briefs")
        self.git("push", "-q", "origin", "develop", "melhoria/qa-vermelhos", "melhoria/outra")
        linhas = self.proximo("--etapa", "E1.455")
        self.assertEqual(self.linha_da_branch(linhas), f"proximo: branch melhoria/qa-vermelhos · head {qa[:7]}")
        self.assertIn("proximo: passo: E1.455 (qa-engineer) · testes vermelhos", linhas)
        self.assertFalse([l for l in linhas if l.startswith("proximo: passo: E1.2")], linhas)

    # --- controle: passa antes e depois ---

    def test_controle_com_um_so_brief_e_sem_etapa_a_linha_e_a_de_hoje(self):
        um = self.branch_com_commit("melhoria/um", "um.txt")
        self.pedido(historico=self.selar(brief("p1-dev-1", "melhoria/um", "E1.1")))
        self.commitar("brief")
        self.git("push", "-q", "origin", "develop", "melhoria/um")
        self.assertEqual(self.linha_da_branch(self.proximo()), f"proximo: branch melhoria/um · head {um[:7]}")

    # --- controle: passa antes e depois ---

    def test_controle_com_um_so_brief_e_sem_etapa_a_linha_e_a_de_hoje(self):
        um = self.branch_com_commit("melhoria/um", "um.txt")
        self.pedido(historico=self.selar(brief("p1-dev-1", "melhoria/um", "E1.1")))
        self.commitar("brief")
        self.git("push", "-q", "origin", "develop", "melhoria/um")
        self.assertEqual(self.linha_da_branch(self.proximo()), f"proximo: branch melhoria/um · head {um[:7]}")

    def test_branch_da_etapa_sem_marca_nem_brief_proprio_nao_herda_a_do_pedido(self):
        self.branch_com_commit("melhoria/um", "um.txt")
        self.pedido(historico=self.selar(brief("p1-dev-1", "melhoria/um", "E1.1")))
        self.commitar("brief")
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.2"))  # a E1.2 não tem marca nem brief: não herda a branch da E1.1
        self.assertTrue(linha.startswith("proximo: branch: não verificável"), linha)

    def test_branch_da_etapa_fora_da_forma_no_brief_nao_vira_branch_nem_e_impressa(self):
        self.branch_com_commit("melhoria/um", "um.txt")
        self.pedido(historico=self.selar(brief("p1-dev-1", "melhoria/um;touch-x", "E1.1")))
        self.commitar("brief hostil")
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
        self.assertTrue(linha.startswith("proximo: branch: não verificável"), linha)
        self.assertNotIn("touch-x", linha)


if __name__ == "__main__":
    unittest.main()
