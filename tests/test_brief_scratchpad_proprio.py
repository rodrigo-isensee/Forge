"""BRIEF-CONFERENCIA-ARTEFATOS-DO-GERADOR (issue 1514, v049 E1.2441): o scratchpad da sessão é de todos os agentes em paralelo; um
agente leu o cov2.txt de outro e tomou uma cobertura falsa como sua, e o `pgrep -f` pegava processos alheios. O `brief gerar` põe no
`## Ler` do brief de código e de parecer a pasta própria `<pedido>-<etapa>` no scratchpad; sem etapa, ou com pedido ou etapa fora da
forma fechada (G-5, `interpolacao_segura`), sem a linha. Sem rede: repositório git temporário, sem `origin`."""
import io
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
from test_selo_e_entrega import PEDIDO, fc  # noqa: E402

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

    def ler(self, etapa, destino="forge:node-backend"):
        """O bloco `## Ler` do brief gerado e o stderr."""
        erro = io.StringIO()
        with redirect_stderr(erro):
            texto, rc, falhas = fc.montar_brief(self.tmp, "exemplo", destino, None, "develop", etapa)
        self.assertEqual(rc, 0, falhas)
        texto = texto if isinstance(texto, str) else "\n".join(texto)
        return texto[texto.index("\n## Ler"):texto.index("\n## Decisões e restrições")], erro.getvalue()

    def test_brief_de_codigo_traz_a_pasta_propria(self):
        ler, _ = self.ler("codigo")
        self.assertIn(LINHA.format("exemplo-codigo"), ler.splitlines())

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


if __name__ == "__main__":
    unittest.main()
