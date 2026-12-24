"""K-164 (v049 E1.3649): o hook `parecer` confere os pareceres com a mesma base do `forge-check pr`. Os fixtures do K-164 passam
pelo `gh pr create`, em que o resultado gravado decide antes do `cmd_pr` (M1 de `tests/mutantes/k164-mesma-base.json`) e em que
a recusa por falta dele também é `R-REVIEW` (M4). Aqui, o `git merge`, que não lê o resultado gravado, e o motivo da recusa."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402 - o módulo, não a classe: a classe importada rodaria de novo aqui
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import git  # noqa: E402
from test_hooks import FIXTURES, Fixture, montar_proc, rodar  # noqa: E402

DA_BASE = "src/outro.js mudou depois do parecer"  # o arquivo que só a develop mudou, trazido pelo merge dela
DO_AUTOR = "src/app.js mudou depois do parecer"


class MesmaBaseDoForgeCheckPr(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria

    def decidir(self, fixture, comando=None):
        """(código, stderr) do hook no repositório do `fixture`, sem resultado gravado do `forge-check pr`. Com `comando`, ele
        roda no lugar do comando do fixture, a partir da develop."""
        dados = json.loads((FIXTURES / "parecer" / f"{fixture}.json").read_text(encoding="utf-8"))
        dados.pop("resultado_do_pr", None)
        if comando:
            dados["entrada"]["tool_input"]["command"] = comando
        tmp = self._pasta_temporaria()
        f = Fixture(tmp / "parecer" / "caso.json", dados)
        raiz, entrada = f.montar(tmp, os.getpid())
        f.executar_passos(raiz, None)
        if comando:
            git("switch", "-q", "develop", cwd=raiz)
        r = rodar("parecer", entrada, raiz, montar_proc(tmp, None), {})
        return r.returncode, r.stderr

    def test_git_merge_depois_do_merge_puro_da_base_libera(self):
        """M1: sem a base no `cmd_pr`, o arquivo que só a develop mudou conta como do autor e o merge é recusado."""
        self.assertEqual(self.decidir("pr-merge-puro-da-base-depois-do-parecer-libera", "git merge feature/x"), (0, ""))
        # o contraste: no mesmo caminho, a mudança do autor é recusada, então o 0 de cima vem da conferência
        codigo, erro = self.decidir("pr-mudanca-do-autor-depois-do-merge-da-base-bloqueia", "git merge feature/x")
        self.assertEqual(codigo, 2, erro)
        self.assertIn(DO_AUTOR, erro)

    def test_base_fora_do_fluxo_recusa_pelo_arquivo_que_a_base_trouxe(self):
        """M4: com a base fora do fluxo aceita, o merge da develop deixa de contar e a recusa passa a ser só a falta do
        resultado gravado, também `R-REVIEW`."""
        codigo, erro = self.decidir("pr-base-fora-do-fluxo-continua-estrita-bloqueia")
        self.assertEqual(codigo, 2, erro)
        self.assertIn(DA_BASE, erro)


if __name__ == "__main__":
    unittest.main()
