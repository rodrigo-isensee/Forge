"""FORGE-FECHAR-PROMOVER-DESCOBRE-TARDE (v049 E1.906): o `--promover <sha> --dry-run` roda o P2 de verdade (só leitura, sem busca).

O `promover-homolog.py --conferir-ref` roda contra a origin/homolog local, como o 1c do --dry-run (`conferir_1c`), e a recusa para com rc 1
antes da rodada real. Reaproveita o ambiente de `test_fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)


class FecharPromoverDryRun(base.AmbienteFechar, unittest.TestCase):
    fechar = base.Fechar.fechar

    def setUp(self):
        super().setUp()
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")

    def promover(self, *extra, sha=None, **env):
        return self.fechar("release-0.9.0", "--promover", sha or self.marca, "--dry-run", *extra, **env)

    def conferido(self):
        p = self.estado / "promover"
        return p.read_text() if p.exists() else ""

    def foto(self):
        """Refs e árvore do clone e refs do servidor: o --dry-run não muda nada."""
        return (self.git("for-each-ref"), self.git("status", "--porcelain", "--untracked-files=all"),
                self.git("ls-remote", "origin"))

    def assert_parou_sem_nada(self, r):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("nada foi aberto nem mesclado", r.stderr)
        self.assertNotIn("[P3]", r.stdout)
        self.assertEqual(self.chamadas(), [])

    # Ataque 1: a recusa do --conferir-ref para o --dry-run com rc 1 e a saída dele (antes: rc 0 e só texto)
    def test_p2_que_recusa_para_com_1_e_a_saida_do_conferir_ref(self):
        r = self.promover(PROMOVER_RC="1", PROMOVER_SAIDA="versão 0.9.0 menor que a 0.9.1 da homolog")
        self.assert_parou_sem_nada(r)
        self.assertIn("versão 0.9.0 menor que a 0.9.1 da homolog", r.stderr)
        self.assertIn("conferido contra a origin/homolog local", r.stderr)
        self.assertEqual(self.conferido(), f"--conferir-ref {self.marca}\n")

    # Ataque 2: --conferir-ref com rc 0 imprime P1 a P6 e sai com 0, sem gh nem servidor
    def test_p2_promovivel_imprime_os_seis_passos_e_sai_com_0(self):
        r = self.promover()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for p in ("P1", "P2", "P3", "P4", "P5", "P6"):
            self.assertIn(f"[{p}]", r.stdout)
        self.assertIn("P2: promovível (contra a origin/homolog local", r.stdout)
        self.assertEqual(self.conferido(), f"--conferir-ref {self.marca}\n")
        self.assertEqual(self.chamadas(), [])

    # Ataque 3: sem a origin/homolog local, para claro antes do script (não o fatal do git)
    def test_sem_origin_homolog_para_com_o_fetch_que_resolve_sem_rodar_o_script(self):
        self.sem_homolog_local()
        r = self.promover()
        self.assert_parou_sem_nada(r)
        self.assertIn("parou no passo P2 do --dry-run: sem a origin/homolog neste clone", r.stderr)
        self.assertIn("git fetch origin homolog", r.stderr)
        self.assertEqual(self.conferido(), "")

    # Ataque 4: script ausente para com 1 (a regra de conferir_1c)
    def test_script_ausente_para_com_1(self):
        r = self.promover(FORGE_PROMOVER=str(self.tmp / "nao-existe.py"))
        self.assert_parou_sem_nada(r)
        self.assertIn("não achei", r.stderr)

    # Ataque 5: sem --dry-run, o caminho real roda o P2 depois do P1, como antes (a recusa para no real também)
    def test_sem_dry_run_o_real_segue_parando_no_p2(self):
        r = self.fechar("release-0.9.0", "--promover", self.marca, "--espera", "0", PROMOVER_RC="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("[P2]", r.stdout)
        self.assertNotIn("[P3]", r.stdout)
        self.assertNotIn("--dry-run: conferido", r.stderr)

    # Ataque 6: sha mal formado ou que não é commit deste clone recusa antes de rodar o script
    def test_sha_mal_formado_ou_sem_commit_recusa_sem_rodar_o_script(self):
        for sha, trecho in (("XYZ", "sha de 40 hex"), ("f" * 40, "não é um commit deste clone")):
            with self.subTest(sha=sha):
                r = self.promover(sha=sha)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(trecho, r.stderr)
                self.assertEqual(self.conferido(), "")

    # Ataque 7: o --dry-run não grava nada (refs, árvore e servidor iguais), passe ou recuse
    def test_dry_run_nao_grava_nada(self):
        for rc in ("0", "1"):
            with self.subTest(rc=rc):
                antes = self.foto()
                self.promover(PROMOVER_RC=rc)
                self.assertEqual(self.foto(), antes)

    def test_o_sha_e_um_blob_nao_um_commit(self):
        blob = subprocess.run(["git", "rev-parse", f"{self.marca}:a"], cwd=self.proj, env=self.env, capture_output=True,
                              text=True, check=True).stdout.strip()
        r = self.promover(sha=blob)
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não é um commit deste clone", r.stderr)
        self.assertEqual(self.conferido(), "")


if __name__ == "__main__":
    unittest.main()
