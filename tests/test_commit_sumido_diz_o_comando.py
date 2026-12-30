"""VOLTAS-REVISOR-WT-COMMIT-SUMIDO (v052 E900.1068): o `parecer conferido` de um PR com a branch apagada só existe em
`refs/pull/<n>/head`, que o `git fetch` não traz. O comando que a mensagem do `forge-check pr` dá é rodado aqui, como quem o copia,
num clone novo de um origin local, e tem de deixar o commit e o pai dele legíveis."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import ambiente_limpo, git  # noqa: E402
from test_revisor_wt import ComParecer  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class ComandoDaMensagem(ComParecer):
    def setUp(self):
        super().setUp()
        self.p = self.parecer("r1")
        git("update-ref", "refs/pull/1/head", self.p, cwd=self.repo)
        git("branch", "-q", "-D", "parecer/r1", cwd=self.repo)
        git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=self.repo)  # como o GitHub, em qualquer versão do protocolo
        self.clone = self.tmp / "clone"
        git("clone", "-q", self.repo.as_uri(), str(self.clone), cwd=self.tmp)  # file://: pelo caminho, o clone copia todo objeto
        self.historico(self.p)

    def le_o_pai(self):
        return subprocess.run(["git", "rev-parse", "-q", "--verify", f"{self.p}^1"], cwd=self.clone, env=ambiente_limpo(),
                              capture_output=True, text=True).stdout.strip()

    def comandos(self):
        saida = self.check("pr", "x", "--ref", "melhoria/x", raiz=self.clone)[1]
        self.assertIn("docs/", saida)  # o forge-check rodou: a branch segue sem os pareceres dela
        return re.findall(r"o git não lê o commit nem o pai dele; rode git (.+) \(VOLTAS-REVISOR-WT\)", saida)

    def test_o_comando_da_mensagem_traz_o_commit_de_branch_apagada(self):
        git("fetch", "-q", cwd=self.clone)
        self.assertEqual(self.le_o_pai(), "")  # o git fetch sozinho não resolve: o caso é o do cartão
        comandos = self.comandos()
        self.assertEqual(len(comandos), 1, comandos)
        git(*comandos[0].split(), cwd=self.clone)
        self.assertEqual(self.le_o_pai(), self.c1)
        self.assertEqual(self.comandos(), [])  # rodado o comando, a mensagem some


if __name__ == "__main__":
    unittest.main()
