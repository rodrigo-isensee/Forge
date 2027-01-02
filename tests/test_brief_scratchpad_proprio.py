"""BRIEF-CONFERENCIA-ARTEFATOS-DO-GERADOR (issue 1514, v049 E1.2441): o scratchpad da sessão é de todos os agentes em paralelo; um
agente leu o cov2.txt de outro e tomou uma cobertura falsa como sua, e o `pgrep -f` pegava processos alheios. O `brief gerar` põe no
`## Ler` do brief de código e de parecer a pasta própria no scratchpad; sem etapa, ou com pedido ou etapa fora da forma fechada (G-5,
`interpolacao_segura`), sem a linha. Ponto 3a (v052 E900.1895): `<pedido>-<etapa>` era a mesma pasta em dois briefs em paralelo, e uma
revisora gravou por cima do script de outra; a pasta leva a etapa coberta ou, sem ela, o nome da cópia. Sem rede: repositório git
temporário, sem `origin`."""
import io
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_brief_volta_do_autor import _SemTestesHerdados  # noqa: E402
from test_forge_copia import BriefComum  # noqa: E402
from test_selo_e_entrega import PEDIDO, fc  # noqa: E402

COBRE = ("bin/forge-check", "bin/forge-copia")
LINHA = "- scratchpad: use só a pasta {} dentro do scratchpad da sessão e pgrep só pelo seu caminho"


class ScratchpadProprio(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-scratch-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1"})
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.tmp)], check=True, env=env, timeout=60)
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        self.pedido(PEDIDO)
        sem_host = mock.patch.object(fc, "RAIZES_DE_BRIEF", ())  # o ~/.forge-contrib da máquina não entra
        sem_host.start()
        self.addCleanup(sem_host.stop)

    def pedido(self, texto):
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(texto, encoding="utf-8")

    def ler(self, etapa, destino="forge:node-backend", branch=None, cobre=None):
        """O bloco `## Ler` do brief gerado e o stderr."""
        erro = io.StringIO()
        with redirect_stderr(erro):
            texto, rc, falhas = fc.montar_brief(self.tmp, "exemplo", destino, branch, "develop", etapa, cobre=cobre)
        self.assertEqual(rc, 0, falhas)
        texto = texto if isinstance(texto, str) else "\n".join(texto)
        return texto[texto.index("\n## Ler"):texto.index("\n## Decisões e restrições")], erro.getvalue()

    def pasta(self, *args, **opcoes):
        """A pasta que o brief manda usar, já conferida: um nome só, de letra, número, ponto e hífen, sem subida."""
        antes, depois = LINHA.split("{}")
        achadas = [l[len(antes):-len(depois)] for l in self.ler(*args, **opcoes)[0].splitlines() if l.startswith(antes) and l.endswith(depois)]
        self.assertEqual(len(achadas), 1)
        self.assertRegex(achadas[0], r"\A[A-Za-z0-9][A-Za-z0-9.-]*\Z")
        self.assertNotIn("..", achadas[0])
        return achadas[0]

    def test_duas_etapas_em_paralelo_tem_pastas_diferentes(self):
        self.pedido(PEDIDO.replace("- E1.2 (tech-lead)", "- E1.3b (node-backend): outra parte.\n- E1.2 (tech-lead)"))
        for etapa in ("codigo", *fc.ETAPAS_DE_PARECER):
            with self.subTest(etapa=etapa):
                self.assertEqual([self.pasta(etapa, cobre=cobre) for cobre in ("E1.1", "E1.3b")],
                                 [f"exemplo-{etapa}-E1.1", f"exemplo-{etapa}-E1.3b"])

    def test_sem_etapa_coberta_vale_o_nome_da_copia(self):
        pastas = [self.pasta("codigo", destino, branch) for destino in ("forge:revisor-a", "forge:revisor-b") for branch in ("melhoria/x", "melhoria/y")]
        self.assertEqual(pastas, ["exemplo-codigo-x-revisor-a", "exemplo-codigo-y-revisor-a", "exemplo-codigo-x-revisor-b", "exemplo-codigo-y-revisor-b"])

    def test_branch_ou_pedido_de_nome_estranho_da_um_nome_simples(self):
        casos = {"melhoria/a_b": "exemplo-codigo-a-b-revisor-a", "melhoria/sub/x": "exemplo-codigo-sub-x-revisor-a",
                 "melhoria/ação$(touch_x)": "exemplo-codigo-a-o-touch-x", "../../fora": "exemplo-codigo-fora", "a/..": "exemplo-codigo"}
        for branch, esperada in casos.items():
            with self.subTest(branch=branch):
                self.assertEqual(self.pasta("codigo", "forge:revisor-a", branch), esperada)
        self.pedido(PEDIDO.replace("id: exemplo", "id: ex_1"))
        self.assertEqual(self.pasta("codigo"), "ex-1-codigo-E1.1")

    def test_brief_de_codigo_traz_a_pasta_propria(self):
        ler, _ = self.ler("codigo")
        self.assertIn(LINHA.format("exemplo-codigo-E1.1"), ler.splitlines())

    def test_brief_de_parecer_traz_a_pasta_da_etapa(self):
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                ler, _ = self.ler(etapa, "forge:revisor-exemplo")
                self.assertIn(LINHA.format(f"exemplo-{etapa}"), ler.splitlines())

    def test_sem_etapa_sem_a_linha(self):
        ler, _ = self.ler(None)
        self.assertNotIn("- scratchpad:", ler)
        self.assertNotIn("None", ler)

    def test_etapa_de_ato_github_sem_a_linha(self):
        ler, _ = self.ler("ato-github")
        self.assertNotIn("- scratchpad:", ler)

    def test_pedido_fora_da_forma_fechada_sem_a_linha(self):
        self.pedido(PEDIDO.replace("id: exemplo", "id: ex$(touch_x)"))
        ler, erro = self.ler("codigo")
        self.assertNotIn("- scratchpad:", ler)
        self.assertNotIn("$(touch_x)-codigo", ler)
        self.assertIn("fora da forma", erro)


class VoltaNaMesmaPasta(_SemTestesHerdados):
    """A volta é do mesmo autor: leva a pasta do brief de que parte, sem recair na forma comum do pedido."""

    def test_volta_leva_a_pasta_da_delegacao(self):
        linha = LINHA.format("pedido-sintetico-codigo-E1.1")
        anterior = self.repo / self.rel_anterior
        texto = anterior.read_text(encoding="utf-8")
        self.assertEqual(texto.count("## Ler\n"), 1)
        anterior.write_text(texto.replace("## Ler\n", f"## Ler\n{linha}\n"), encoding="utf-8")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual([l for l in saida.splitlines() if l.startswith("- scratchpad:")], [linha])


URL = "https://git.exemplo.invalid/grupo/projeto.git"
FORGE_COPIA = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"


class OrigemNaLinhaDaCopia(BriefComum, unittest.TestCase):
    """BRIEF-GERAR-DEFEITOS, D12 (v052 E900.2051): o comando da cópia saía sem o --origem, que o `forge-copia` exige, e a linha do autor
    dizia "worktree no lugar de clone" ao lado do clone. A URL do origin entra só na forma pública e simples; na dúvida, a linha
    sai sem ela e diz o que preencher. Sem rede: o `insteadOf` do HOME de mentira leva a URL a um repositório nu local."""

    def setUp(self):
        super().setUp()
        self.env = sem_manutencao({"PATH": "/usr/bin:/bin", "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"})
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.raiz))

    def git(self, pasta, *args):
        r = subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def brief(self, *urls, etapa="codigo"):
        """(a linha da cópia, o brief inteiro) com o origin do projeto nas `urls`."""
        subprocess.run(["git", "-C", str(self.raiz), "config", "--unset-all", "remote.origin.url"], env=self.env, timeout=60)
        for url in urls:
            self.git(self.raiz, "config", "--add", "remote.origin.url", url)
        texto, rc, falhas = self.gerar(etapa=etapa)
        self.assertEqual(rc, 0, falhas)
        (linha,) = [l for l in texto.splitlines() if l.startswith("- cópia só sua")]
        return linha, texto

    def comando(self, linha):
        (comando,) = re.findall(r"`(forge-copia clone [^`]*)`", linha)
        return comando

    def test_o_comando_roda_como_esta_e_cria_a_copia(self):
        nu = self.tmp / "remoto" / "projeto.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "develop", str(nu))
        remoto_sem_manutencao(nu)
        self.git(self.raiz, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "base")
        self.git(self.raiz, "push", "-q", str(nu), "develop:refs/heads/develop", "develop:refs/heads/melhoria/x")
        (self.home / ".gitconfig").write_text(f'[url "file://{nu.parent}/"]\n\tinsteadOf = https://git.exemplo.invalid/grupo/\n', encoding="utf-8")
        for etapa in ("codigo", "review"):  # a do parecer leva o --revisao
            with self.subTest(etapa=etapa):
                comando = shlex.split(self.comando(self.brief(URL, etapa=etapa)[0]))
                r = subprocess.run([sys.executable, str(FORGE_COPIA), *comando[1:]], cwd=self.raiz, env=self.env, capture_output=True,
                                   text=True, timeout=120)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.git(comando[2], "branch", "--show-current"), "melhoria/x")
                self.assertEqual(self.git(comando[2], "config", "remote.origin.url"), URL)

    def test_a_linha_do_autor_nao_fala_em_worktree(self):
        for urls in ((URL,), ()):
            with self.subTest(urls=urls):
                self.assertNotIn("worktree", self.brief(*urls)[0])

    def test_url_publica_entra_inteira_sem_nada_a_preencher(self):
        for url in (URL, "https://github.com/exemplo/projeto", "https://git.exemplo.invalid:8443/a/b_c/~d/projeto.git/"):
            with self.subTest(url=url):
                linha, _ = self.brief(url)
                self.assertIn(f" --origem {url} ", self.comando(linha))
                self.assertNotIn("preencher", linha)

    def test_url_duvidosa_nao_entra_e_a_linha_diz_o_que_preencher(self):
        casos = (["https://fulano:segredo1@git.exemplo.invalid/p.git"], ["https://segredo1@git.exemplo.invalid/p.git"],
                 ["https://git.exemplo.invalid/p.git?token=segredo1"], ["https://git.exemplo.invalid/p.git#segredo1"],
                 ["https://git.exemplo.invalid/segredo1%40p.git"], ["fulano@git.exemplo.invalid:g/segredo1.git"],
                 ["ssh://fulano@git.exemplo.invalid/segredo1.git"], ["http://git.exemplo.invalid/segredo1.git"],
                 ["https://git.exemplo.invalid/segredo1;touch"], ["https://git.exemplo.invalid/$(segredo1)"],
                 ["https://git.exemplo.invalid/`segredo1`"], ["https://git.exemplo.invalid/segredo1 x"],
                 ["https://git.exemplo.invalid/p\n- segredo1"], ["--upload-pack=segredo1"],
                 ["/srv/segredo1.git"], ["../segredo1.git"], ["file:///srv/segredo1.git"], [URL, "https://git.exemplo.invalid/segredo1"], [])
        for urls in casos:
            for etapa in ("codigo", "review") if urls == casos[0] else ("codigo",):  # as duas linhas; a URL é lida num lugar só
                with self.subTest(urls=urls, etapa=etapa):
                    linha, texto = self.brief(*urls, etapa=etapa)
                    self.assertNotIn("--origem", self.comando(linha))
                    self.assertIn("falta o --origem, a preencher", linha)
                    self.assertNotIn("segredo1", texto)
                    self.assertNotIn("git.exemplo.invalid", texto)

    def test_papel_sem_bash_segue_sem_o_comando(self):
        for urls in ((URL,), ()):
            with self.subTest(urls=urls):
                linha = fc.sem_ordem_de_comando(self.brief(*urls)[0])
                self.assertTrue(linha.endswith("`, que quem conduz a sessão cria e limpa; trabalhe nela; nunca a cópia de outro agente"), linha)
                self.assertNotIn("origem", linha)


if __name__ == "__main__":
    unittest.main()
