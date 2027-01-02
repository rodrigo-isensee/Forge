"""BRIEF-CONFERENCIA-ARTEFATOS-DO-GERADOR (issue 1514, v049 E1.2441): o scratchpad da sessão é de todos os agentes em paralelo; um
agente leu o cov2.txt de outro e tomou uma cobertura falsa como sua, e o `pgrep -f` pegava processos alheios. O `brief gerar` põe no
`## Ler` do brief de código e de parecer a pasta própria no scratchpad; sem etapa, ou com pedido ou etapa fora da forma fechada (G-5,
`interpolacao_segura`), sem a linha. Ponto 3a (v052 E900.1895): `<pedido>-<etapa>` era a mesma pasta em dois briefs em paralelo, e uma
revisora gravou por cima do script de outra; a pasta leva a etapa coberta ou, sem ela, o nome da cópia. Sem rede: repositório git
temporário, sem `origin`."""
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_brief_volta_do_autor import _SemTestesHerdados  # noqa: E402
from test_selo_e_entrega import PEDIDO, fc  # noqa: E402

LINHA = "- scratchpad: use só a pasta {} dentro do scratchpad da sessão e pgrep só pelo seu caminho"
PAPEL = {"codigo": "node-backend", "review": "tech-lead", "seguranca": "security-engineer", "qa": "qa-engineer"}  # quem dá o parecer de cada etapa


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
        pedido = PEDIDO.replace("- E1.2 (tech-lead)", "- E1.3b (node-backend): outra parte.\n- E1.2 (tech-lead)")
        for etapa in ("codigo", *fc.ETAPAS_DE_PARECER):
            with self.subTest(etapa=etapa):
                self.pedido(pedido.replace("(node-backend)", f"({PAPEL[etapa]})"))
                self.assertEqual([self.pasta(etapa, f"forge:{PAPEL[etapa]}", cobre=cobre) for cobre in ("E1.1", "E1.3b")],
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


if __name__ == "__main__":
    unittest.main()
