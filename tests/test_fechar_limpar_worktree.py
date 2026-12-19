"""WORKTREE-REMOVE-LIMPAR-E-FECHAR, corte 2 (v049 E1.2958): o passo 7 do `bin/forge-fechar` tira a worktree da branch só pelo
`forge-copia limpar` (troca de nome e rmtree pelo descritor), nunca por `git worktree remove` nem `prune`, que apagam pelo caminho e
seguem o link trocado; a pendência e o --sem-limpar mandam o `forge-copia limpar`.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos) sem herdar os testes dele.
"""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)


class LimparWorktree(base.AmbienteFechar, unittest.TestCase):
    fechar = base.Fechar.fechar
    com_worktree = base.Fechar.com_worktree
    resumo = base.Fechar.resumo
    marcas = base.Fechar.marcas
    arvores = base.Fechar.arvores

    def test_worktree_sai_pelo_forge_copia_sem_worktree_remove_nem_prune(self):
        wt = self.com_worktree()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertFalse(wt.exists())
        self.assertEqual(len(self.arvores()), 1)
        self.assertEqual(self.marcas("git worktree remove"), [])
        self.assertEqual(self.marcas("git worktree prune"), [])
        self.assertEqual(len(self.marcas("forge-copia gh")), 1)  # o forge-copia releu o fim do item antes de apagar
        self.assertIn(f"forge-copia: apaguei a cópia {wt}", r.stdout)

    def test_link_trocado_para_outra_pasta_nao_apaga_o_alvo(self):
        # A pasta da worktree vira link para outra, idêntica (o .git aponta para a mesma administração): quem apaga pelo caminho segue o
        # link e leva o alvo; o forge-copia confere o caminho real, recusa e a worktree fica pendente.
        wt = self.com_worktree()
        alvo = self.tmp / "alvo"
        shutil.copytree(wt, alvo, symlinks=True)
        shutil.rmtree(wt)
        wt.symlink_to(alvo)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertTrue((alvo / "b").is_file(), "o alvo do link foi apagado")
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=pendente branch=pendente clone=nenhum"])
        self.assertIn(f"forge-copia limpar {wt}", r.stdout.split("pendente, rode:\n")[1].splitlines())
        self.assertEqual(self.marcas("git worktree remove"), [])

    def test_sem_limpar_imprime_o_forge_copia_limpar_da_worktree(self):
        wt = self.com_worktree()
        r = self.fechar("p1", "--ref", "melhoria/x", "--sem-limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        pendentes = r.stdout.split("pendente, rode:\n")[1].splitlines()
        self.assertEqual(pendentes[1], f"forge-copia limpar {wt}")
        self.assertFalse(any("worktree remove" in p for p in pendentes), pendentes)
        self.assertTrue(wt.is_dir())


if __name__ == "__main__":
    unittest.main()
