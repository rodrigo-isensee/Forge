"""E1.467 (v049): testes do PR 1 do desenho `PROXIMO-LE-SO-ARVORE-LOCAL` (docs/arquitetura/v049-proximo-le-so-arvore-local.md): com `--etapa`,
o `forge-check proximo` diz a branch DA ETAPA (o `[branch melhoria/…]` do texto, senão o `Branch:` do brief selado com `Cobre:` igual) e o
head do origin (`ls-remote`), com `(não conferido no origin)` quando o origin não responde; sem `--etapa` e com várias branches, `várias (<n>)`.
Os testes de correção caem na base e passam com o PR 1; os controles passam nos dois lados. Arquivo novo, sem tocar nos testes de `test_proximo`."""
import hashlib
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
# T6: o ambiente do teste é só PATH, HOME, LANG e as GIT_* do próprio teste (nada de GIT_DIR, GIT_* ou GH_* herdado do CI).
AMBIENTE = sem_manutencao({**{k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ},
                           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})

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
        """Grava cada `(texto, caminho)` e devolve as linhas de selo do Histórico (`- <data> <hora>: brief selado <caminho> <sha256>`),
        com o sha256 real dos bytes gravados (T1): o selo confere, e o brief editado depois não confere."""
        for texto, caminho in briefs:
            self.gravar(caminho, texto)
        return "".join(f"- 2026-10-19 11:00: brief selado {caminho} {hashlib.sha256((self.repo / caminho).read_bytes()).hexdigest()}\n"
                       for _, caminho in briefs)

    def proximo(self, *extra):
        r = subprocess.run([sys.executable, "-I", FORGE_CHECK, "--raiz", str(self.repo), "proximo", "p1", *extra], capture_output=True, text=True,
                           env=com_gh_falso(dict(AMBIENTE, HOME=str(self.tmp / "home"))), timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout.splitlines()

    def linha_da_branch(self, linhas):
        achadas = [l for l in linhas if l.startswith("proximo: branch")]
        self.assertEqual(len(achadas), 1, linhas)
        return achadas[0]

    def git_rc(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True, env=AMBIENTE).returncode

    def clone_b(self):
        """Segundo clone do origin, com outro `.git`: o que ele empurra ou apaga a raiz só vê pelo `ls-remote`, nunca por objeto nem rastreio."""
        b = self.tmp / "b"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(b)], check=True, capture_output=True, env=AMBIENTE)
        return lambda *args: subprocess.run(["git", "-C", str(b), *args], check=True, capture_output=True, text=True, env=AMBIENTE).stdout.strip()

    def etapa_um_com_marca_e_brief(self, nome):
        """E1.1 com `[branch <nome>]` no texto E brief selado de `Branch: <nome>` (`Cobre: E1.1`): a base lê o brief, o PR 1a lê o texto;
        o teste de correção cai na base pelo valor lido (head velho), não por ela ignorar o `[branch]`. Devolve o sha da branch."""
        sha = self.branch_com_commit(nome, nome.split("/")[1] + ".txt")
        self.pedido(marca1=f"[branch {nome}]", historico=self.selar(brief("p1-dev-1", nome, "E1.1")))
        self.commitar("etapa com marca e brief")
        self.git("push", "-q", "origin", "develop", nome)
        return sha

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

    def test_branch_da_etapa_tem_o_head_do_origin_sem_fetch_nem_objeto_novo_na_raiz(self):
        """T2: o head novo vem de outro clone; a raiz o lê pelo `ls-remote`. Um `fetch` (mutante M7) traria o objeto e moveria o rastreio."""
        um = self.etapa_um_com_marca_e_brief("melhoria/um")
        b = self.clone_b()
        b("switch", "-q", "--no-track", "-c", "melhoria/um", "origin/melhoria/um")
        b("commit", "-q", "--allow-empty", "-m", "segundo commit da um")
        novo = b("rev-parse", "HEAD")
        b("push", "-q", "origin", "melhoria/um")
        self.assertNotEqual(um, novo)
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.1")), f"proximo: branch melhoria/um · head {novo[:7]}")
        self.assertNotEqual(self.git_rc("cat-file", "-e", f"{novo}^{{commit}}"), 0, "o proximo trouxe o objeto novo para a raiz (fetch)")
        self.assertEqual(self.git("rev-parse", "refs/remotes/origin/melhoria/um"), um, "o proximo moveu o rastreio (fetch)")

    def branch_empurrada_e_apagada_por_outro_clone(self):
        """T5: a raiz empurra `melhoria/y` (o rastreio fica no sha S, pelo refspec de fetch do `remote add` do setUp) e o clone B a apaga no
        origin. Devolve S. A precondição é afirmada: sem rastreio em S, o mutante M5b (head do rastreio) passaria em silêncio (R-1)."""
        s = self.etapa_um_com_marca_e_brief("melhoria/y")
        self.assertEqual(self.git("config", "--get-all", "remote.origin.fetch"), "+refs/heads/*:refs/remotes/origin/*")
        self.assertEqual(self.git("rev-parse", "refs/remotes/origin/melhoria/y"), s)
        self.clone_b()("push", "-q", "origin", "--delete", "melhoria/y")
        return s

    def test_branch_da_etapa_apagada_no_origin_por_outro_clone_diz_ausente_e_nao_o_rastreio_velho(self):
        s = self.branch_empurrada_e_apagada_por_outro_clone()
        self.git("branch", "-q", "-D", "melhoria/y")  # sem ref local: só resta o rastreio velho em S
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
        self.assertIn("ausente no origin", linha)
        self.assertNotIn(s[:7], linha)

    def test_branch_da_etapa_apagada_no_origin_com_ref_local_diz_local_nao_enviado(self):
        s = self.branch_empurrada_e_apagada_por_outro_clone()
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
        self.assertIn(f"ausente no origin · local {s[:7]} não enviado", linha)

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
        self.assertEqual(self.linha_da_branch(self.proximo("--etapa", "E1.455")), f"proximo: branch melhoria/qa-vermelhos · head {qa[:7]}")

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

    def test_branch_da_etapa_com_cobre_por_prefixo_nao_conta(self):
        """Só um brief selado, `Cobre: E1.10` e `Branch: melhoria/dez`; `--etapa E1.1` não pode herdar a `melhoria/dez` (M5: `startswith`)."""
        self.branch_com_commit("melhoria/dez", "dez.txt")
        self.pedido(historico=self.selar(brief("p1-dev-10", "melhoria/dez", "E1.10")))
        self.commitar("brief da E1.10")
        self.git("push", "-q", "origin", "develop", "melhoria/dez")
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
        self.assertTrue(linha.startswith("proximo: branch: não verificável"), linha)
        self.assertNotIn("melhoria/dez", linha)

    def test_branch_da_etapa_com_duas_marcas_distintas_no_texto_nao_e_verificavel(self):
        self.branch_com_commit("melhoria/um", "um.txt")
        self.branch_com_commit("melhoria/dois", "dois.txt")
        self.pedido(marca1="[branch melhoria/um] [branch melhoria/dois]", historico=self.selar(brief("p1-dev-1", "melhoria/um", "E1.1")))
        self.commitar("duas marcas")
        self.git("push", "-q", "origin", "develop", "melhoria/um", "melhoria/dois")
        linha = self.linha_da_branch(self.proximo("--etapa", "E1.1"))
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
