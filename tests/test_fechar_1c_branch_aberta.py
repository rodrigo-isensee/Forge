"""I-077 (com I-216 e I-194; v049 E1.250): o 1c do forge-fechar não barra a branch aberta antes da promoção.

I-216: o --dry-run confere a mesma árvore do passo real (o merge com a base, se ela não está no head), não só o head da branch.
FECHAR-LOCAL-ATRAS-AVANCA (I-194): a branch local atrás do servidor, sem árvore que a use, avança (só fast-forward) para o head dele antes do 1c.

Reaproveita o ambiente de `test_fechar_base_andou.Teste` (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_base_andou as andou  # noqa: E402


class Ambiente(unittest.TestCase):
    """Só o ambiente de `andou.Teste` (sem herdar a classe: os testes dela seriam coletados de novo aqui)."""
    setUp, tearDown, git, fechar = andou.Teste.setUp, andou.Teste.tearDown, andou.Teste.git, andou.Teste.fechar
    merges, chamadas, base_anda, conferidos_no_1c = andou.Teste.merges, andou.Teste.chamadas, andou.Teste.base_anda, andou.Teste.conferidos_no_1c


class DryRunConfereOMerge(Ambiente):
    def test_dry_run_com_a_base_a_frente_confere_o_merge_e_nao_o_head(self):
        antigo = self.git("rev-parse", "melhoria/x")
        self.base_anda({"outro.md": "x\n"})
        base_sha = self.git("rev-parse", "develop")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        conferido = self.conferidos_no_1c()[0]
        self.assertEqual(self.git("rev-list", "--parents", "-n", "1", conferido).split(), [conferido, antigo, base_sha])
        self.assertIn("1c: confiro a árvore do merge de origin/develop em melhoria/x", r.stdout)

    def test_dry_run_com_a_base_no_head_confere_o_head(self):
        antigo = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.conferidos_no_1c(), [antigo])


class LocalAtrasAvanca(Ambiente):
    def servidor_anda(self, ramo="melhoria/x"):
        """Um commit novo em `ramo` enviado de outro clone: a branch local daqui fica atrás do servidor. Devolve o sha novo."""
        outro = self.tmp / "outro"
        self.git("clone", "-q", "-b", ramo, str(self.remoto), str(outro), cwd=self.tmp)
        (outro / "c").write_text("3\n")
        self.git("add", "c", cwd=outro)
        self.git("commit", "-q", "-m", "feat: c", cwd=outro)
        self.git("push", "-q", "origin", ramo, cwd=outro)
        return self.git("rev-parse", "HEAD", cwd=outro)

    def test_local_atras_avanca_e_o_1c_confere_o_head_do_servidor(self):
        novo = self.servidor_anda()
        r = self.fechar("p1", "--ref", "melhoria/x", "--sem-limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("registro: a branch local melhoria/x estava atrás do servidor", r.stdout)
        self.assertEqual(self.conferidos_no_1c(), [novo])
        self.assertTrue(any(f"--match-head-commit {novo}" in m for m in self.merges()))

    def test_branch_em_dia_nao_avanca(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--sem-limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertNotIn("estava atrás do servidor", r.stdout)

    def test_local_divergente_nao_avanca_e_para_no_passo_2(self):
        self.servidor_anda()
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "d").write_text("4\n")
        self.git("add", "d")
        self.git("commit", "-q", "-m", "feat: d")
        local = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "develop")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2: o head local", r.stderr)
        self.assertEqual(self.git("rev-parse", "melhoria/x"), local)

    def test_branch_usada_por_uma_arvore_nao_avanca(self):
        self.servidor_anda()
        self.git("worktree", "add", "-q", str(self.tmp / "wt-x"), "melhoria/x")
        antigo = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertNotIn("estava atrás do servidor", r.stdout)
        self.assertEqual(self.git("rev-parse", "melhoria/x"), antigo)

    def test_avanco_que_falha_para_no_passo_1(self):
        self.servidor_anda()
        (self.estado / "falha_update-ref").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 1: não consegui avançar a branch local melhoria/x", r.stderr)


if __name__ == "__main__":
    unittest.main()
