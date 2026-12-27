"""v052 E900.489 e E900.504 (FECHAR-DEFEITOS-TRIADOS): na limpeza sem merge (`forge-fechar --limpar` de PR fechado), o clone que o
`forge-copia limpar` recusa tem como pendência o status com `--ignored` e, com marca no índice, também o `ls-files -v`, porque o status não
mostra a mudança marcada e o `ls-files` não lista o arquivo novo, no stage ou ignorado; a cópia fica no disco.

Reaproveita o ambiente de `test_forge_fechar.LimparSemMerge` (HOME temporário, git sem `GIT_*` herdado e gh falso de `test_fechar.Fechar`).
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_forge_fechar as ff  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

COBRE = ("bin/forge-fechar",)
PREFIXO = "GIT_NO_LAZY_FETCH=1 git --no-pager --no-optional-locks -c core.fsmonitor= -C "
STATUS = "status --short --branch --ignored --ignore-submodules=dirty"
AVISO = "que o git status não mostra) ou o índice não se lê; confira com "


class SemMergeCloneMarcado(unittest.TestCase):
    S = ff.LimparSemMerge
    setUp, setUp_f, tearDown, git, fechar, clone, limpar = S.setUp, S.setUp_f, S.tearDown, S.git, S.fechar, S.clone, S.limpar

    def marcado(self, nome, marca):  # o status vazio prova que só o índice denuncia a mudança
        d = self.clone(nome)
        self.git("update-index", marca, "a", cwd=d)
        (d / "a").write_bytes(b"so aqui\n")
        self.assertEqual(self.git("status", "--porcelain", cwd=d), "")
        return d

    def pendente(self, r, *pastas):
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertIn("limpeza: sem merge, cópias apagadas=0", r.stdout)
        for d in pastas:
            self.assertTrue(d.is_dir())

    def colar(self, r, fim):  # roda num shell a linha sugerida, como quem a cola no terminal
        comando = next(linha for linha in r.stdout.splitlines() if linha.endswith(fim))
        saida = subprocess.run(["bash", "-c", comando], cwd=self.tmp, env=self.env, capture_output=True, text=True, check=True, timeout=60)
        return saida.stdout.splitlines()

    def aponta_a_marca(self, r, d):  # as duas conferências, da mesma pasta
        pasta = str(d).replace(" ", "\\ ")  # como o printf %q escreve o espaço
        self.assertIn(f"\n{PREFIXO}{pasta} {STATUS}\n{PREFIXO}{pasta} ls-files -v\n", r.stdout)
        self.assertIn(f"{AVISO}{PREFIXO}{pasta} ls-files -v\n", r.stderr)

    def aponta_o_status(self, r, d):
        self.assertIn(f"\n{PREFIXO}{d} {STATUS}\n", r.stdout)
        self.assertNotIn(f"-C {d} ls-files", r.stdout + r.stderr)

    def test_skip_worktree_sai_com_o_ls_files(self):
        d = self.marcado("c1", "--skip-worktree")
        r = self.limpar()
        self.pendente(r, d)
        self.aponta_a_marca(r, d)
        self.assertEqual((d / "a").read_bytes(), b"so aqui\n")

    def test_assume_unchanged_em_pasta_com_espaco_sai_com_o_ls_files(self):
        d = self.marcado("c com espaço", "--assume-unchanged")
        r = self.limpar()
        self.pendente(r, d)
        self.aponta_a_marca(r, d)
        self.assertIn("h a", self.colar(r, " ls-files -v"))

    def test_marca_com_arquivo_novo_e_no_stage_sai_com_as_duas(self):
        d = self.marcado("c1", "--skip-worktree")
        (d / "novo").write_text("x\n")
        (d / "no-stage").write_text("x\n")
        self.git("add", "no-stage", cwd=d)
        r = self.limpar()
        self.pendente(r, d)
        status = self.colar(r, STATUS)
        self.assertIn("?? novo", status)
        self.assertIn("A  no-stage", status)
        self.assertIn("S a", self.colar(r, " ls-files -v"))

    def test_clone_sujo_comum_segue_com_o_status(self):
        d = self.clone()
        (d / "novo").write_text("x\n")
        r = self.limpar()
        self.pendente(r, d)
        self.aponta_o_status(r, d)

    def test_clone_preso_so_por_ignorado_recebe_a_que_o_mostra(self):
        d = self.clone()
        (d / ".git" / "info").mkdir(exist_ok=True)
        with (d / ".git" / "info" / "exclude").open("a") as f:
            f.write("segredo.local\n")
        (d / "segredo.local").write_text("x\n")
        r = self.limpar()
        self.pendente(r, d)
        self.aponta_o_status(r, d)
        self.assertIn("!! segredo.local", self.colar(r, STATUS))

    def test_clone_apagado_nao_entra_na_pendencia(self):
        d = self.clone()
        r = self.limpar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertFalse(d.exists())
        self.assertIn("limpeza: sem merge, cópias apagadas=1", r.stdout)
        self.assertNotIn("pendente", r.stdout)

    def test_cada_clone_e_julgado_pelo_indice_dele(self):  # nem o anterior nem o último da lista decidem pelo outro
        marcado, sujo, outro = self.marcado("c1", "--skip-worktree"), self.clone("c2"), self.marcado("c3", "--assume-unchanged")
        (sujo / "novo").write_text("x\n")
        r = self.limpar()
        self.pendente(r, marcado, sujo, outro)
        self.aponta_a_marca(r, marcado)
        self.aponta_o_status(r, sujo)
        self.aponta_a_marca(r, outro)


if __name__ == "__main__":
    unittest.main()
