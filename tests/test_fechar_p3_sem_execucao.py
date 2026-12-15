"""v049 E1.2222 (defeito I-264, FECHAR-P3-SEM-EXECUCAO): no `forge-fechar --promover`, o P3 não espera o prazo inteiro (--espera-ci,
padrão 3600 s) quando o commit da marca não tem execução de CI de push porque a develop andou depois dela. Sem execução na 1.ª leitura e
com a marca fora do topo da develop, a espera tem carência curta (FORGE_FECHAR_INTERVALO x 2) e o P3 segue como no cancelado (aviso em
stderr; decide o CI do PR de promoção, P6). A marca no topo da develop espera como antes, e uma execução que aparece na carência devolve
o prazo inteiro.

Reaproveita o ambiente de `test_fechar_lote.Ambiente` (repositório temporário, `gh` e `git` falsos, env de `ambiente_git.sem_manutencao`).
"""
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_lote as lote  # noqa: E402  (o módulo, não as classes: seriam coletadas de novo aqui)

AVISO = "não tem execução de CI de push"


class P3SemExecucao(lote.Ambiente):
    """A marca da promoção 0.9.0 fica um commit atrás do topo da develop no servidor, como no caso real do I-264."""

    def setUp(self):
        super().setUp()
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        (self.proj / "depois").write_text("item depois da marca\n")
        self.git("add", "depois")
        self.git("commit", "-q", "-m", "feat: item depois da marca")
        self.depois = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")
        (self.estado / "base_final").write_text("homolog")

    def promover(self, sha, *extra):
        t0 = time.monotonic()
        r = self.fechar("release-0.9.0", "--promover", sha, *extra, FORGE_FECHAR_INTERVALO="1")
        return r, time.monotonic() - t0

    def leituras(self, sha):
        return [c for c in self.runs() if f"--commit {sha}" in c]

    def test_marca_atras_do_topo_sem_execucao_segue_em_segundos(self):
        (self.estado / f"runs_{self.marca}").write_text("")
        r, dt = self.promover(self.marca, "--espera-ci", "30")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertLess(dt, 15, "a carência é de 2 intervalos, não o --espera-ci")
        self.assertIn(f"aviso: o commit {self.marca[:7]} da develop {AVISO}", r.stderr)
        self.assertIn("decide o CI do PR de promoção", r.stderr)
        self.assertIn("promovida: a homolog recebeu o commit da marca", r.stdout)
        self.assertGreaterEqual(len(self.leituras(self.marca)), 2, "relê na carência antes de desistir")
        self.assertLessEqual(len(self.leituras(self.marca)), 4)

    def test_marca_no_topo_sem_execucao_espera_o_prazo_como_antes(self):
        (self.estado / f"runs_{self.depois}").write_text("")
        # O forge-fechar conta o prazo por $SECONDS (resolução de 1 s): o prazo inteiro de 6 s pode acabar com pouco mais de 5 s reais
        # (E1.2285: 3,46 s e 3,71 s com prazo 4 no CI). A carência (2 intervalos de 1 s) acaba em uns 3 s; o limite de 5 s separa os dois.
        r, dt = self.promover(self.depois, "--espera-ci", "6")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertGreaterEqual(dt, 5, "sem carência: o prazo inteiro (6 s, menos 1 s da resolução do $SECONDS)")
        self.assertIn("parou no passo P3", r.stderr)
        self.assertIn("não terminou no prazo", r.stderr)
        self.assertNotIn(AVISO, r.stderr)
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/promocao/0.9.0"), "")

    def test_execucao_que_aparece_na_carencia_devolve_o_prazo_inteiro(self):
        # 1.ª leitura sem execução; depois uma em andamento por 4 leituras (além da carência de 2 s) e, por fim, verde
        (self.estado / "runs_vazias").write_text("1")
        (self.estado / "runs_pendentes").write_text("4")
        r, _ = self.promover(self.marca, "--espera-ci", "60")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"CI do push na develop verde no {self.marca[:7]}", r.stdout)
        self.assertNotIn(AVISO, r.stderr)
        self.assertEqual(len(self.leituras(self.marca)), 6)

    def test_dry_run_da_promocao_sem_mudanca(self):
        r = self.fechar("release-0.9.0", "--promover", self.marca, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("verde (cancelado avisa e segue; o CI do PR decide)", r.stdout)
        self.assertEqual(self.leituras(self.marca), [])


if __name__ == "__main__":
    unittest.main()
