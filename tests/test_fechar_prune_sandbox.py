"""WORKTREE-PRUNE-SANDBOX, revisto pelo WORKTREE-REMOVE-LIMPAR-E-FECHAR (v049 E1.2958): o passo 7 do `bin/forge-fechar` não roda o
`git worktree prune` (nem depois de uma remoção que deu certo), e os metadados que o sandbox prende viram registro, sem pendência.

Reaproveita o ambiente de `test_fechar_orfao.Teste` (repositório temporário, `gh`, `forge-check` e `git` falsos) sem herdar os testes dele.
"""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_orfao as orfao  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

# $ESTADO/meta_presa guarda o caminho dos metadados da worktree: depois que o forge-copia os apaga, a pasta volta a existir na próxima
# leitura do registro, como a que o sandbox prende (config.worktree e commondir montados), sem o gitdir (o git não a lista mais).
GIT_META_PRESA = r'''#!/usr/bin/env bash
if [ -f "$ESTADO/meta_presa" ] && [[ " $* " == *" worktree list "* ]] && [ ! -d "$(cat "$ESTADO/meta_presa")" ]; then
  mkdir -p "$(cat "$ESTADO/meta_presa")" && : > "$(cat "$ESTADO/meta_presa")/config.worktree"
fi
exec "$(dirname "$0")/git-orfao" "$@"
'''


class Teste(unittest.TestCase):
    tearDown = orfao.Teste.tearDown
    git = orfao.Teste.git
    fechar = orfao.Teste.fechar
    chamadas = orfao.Teste.chamadas
    com_worktree = orfao.Teste.com_worktree
    resumo = orfao.Teste.resumo
    marcas = orfao.Teste.marcas
    log_de = orfao.Teste.log_de
    arvores = orfao.Teste.arvores

    def setUp(self):
        orfao.Teste.setUp(self)
        bin_ = self.tmp / "bin"
        (bin_ / "git").rename(bin_ / "git-orfao")
        (bin_ / "git").write_text(GIT_META_PRESA, encoding="utf-8")
        (bin_ / "git").chmod(0o755)

    def test_remocao_que_da_certo_nao_poda_o_registro_orfao_de_outra_sessao(self):
        wt = self.com_worktree()
        outra = self.tmp / "wt-outra"
        self.git("worktree", "add", "-q", "-b", "melhoria/outra", str(outra))
        shutil.rmtree(outra)  # o registro que outra sessão deixou para trás
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertEqual(self.marcas("git worktree prune"), [])
        self.assertNotIn("prune tirou", r.stdout)
        self.assertTrue((self.proj / ".git" / "worktrees" / "wt-outra").exists())
        self.assertFalse(wt.exists())
        self.assertNotIn("metadados da worktree ficaram", r.stdout)

    def test_metadados_presos_pelo_sandbox_viram_registro_sem_pendencia(self):
        self.com_worktree()
        meta = (self.proj / ".git" / "worktrees" / "wt-x").resolve()
        (self.estado / "meta_presa").write_text(str(meta))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertIn(f"registro: os metadados da worktree ficaram em {meta} (o sandbox os prende nesta sessão)", r.stdout)
        self.assertNotIn("pendente, rode:", r.stdout)
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def test_worktree_que_fica_nao_fala_de_metadados_presos(self):
        wt = self.com_worktree()
        self.git("worktree", "lock", str(wt))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue(wt.exists())
        self.assertNotIn("metadados da worktree ficaram", r.stdout)
        self.assertEqual(self.marcas("git worktree prune"), [])


if __name__ == "__main__":
    unittest.main()
