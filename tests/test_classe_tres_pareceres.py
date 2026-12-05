"""CLASSE-T-CONTRA-CI (v049 E1.363; o merge do PR 1146 ficou BLOCKED): no Forge, com a base fora da promoção, o `forge-check classe`
e o `exigidos_do_pr` (e os herdeiros: entrega, parecer publicar, proximo, H8) pedem os três pareceres que a catraca do CI exige
(`exigir_os_tres`, fonte `TRES_PARECERES`), sem mudar a classe. Num projeto e na promoção, nada muda. Sem rede."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_isencoes import FORGE_CHECK, Repo, fc, git  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

CATRACA = fc.carregar_catraca()
TRES = list(CATRACA.TRES_PARECERES)


def ambiente_limpo(home):
    """Sem GIT_* nem FORGE_* herdados: o subprocesso só vê o repositório temporário."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_"))}
    env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return env


class ForgeRepo(Repo):
    """O repositório temporário vira um clone do Forge (manifesto `forge`, sem `.forge/versao`) antes da branch de trabalho."""

    def setUp(self):
        super().setUp()
        git("switch", "-q", "develop", cwd=self.tmp)
        self.commitar({".claude-plugin/plugin.json": json.dumps({"name": "forge"}) + "\n"}, "manifesto")
        git("branch", "-q", "main", cwd=self.tmp)
        for nome in ("develop", "main"):  # as formas `origin/<base>` e `refs/remotes/origin/<base>` que o pr_da_cli resolve
            git("update-ref", f"refs/remotes/origin/{nome}", nome, cwd=self.tmp)
        git("switch", "-q", "melhoria/x", cwd=self.tmp)
        git("merge", "-q", "--ff-only", "develop", cwd=self.tmp)

    def classe(self, base):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.tmp), "classe", "--base", base, "--json"],
                           capture_output=True, text=True, timeout=60, env=ambiente_limpo(self.tmp / "home"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout)


class TresNoForge(ForgeRepo):
    def test_t_na_develop_pede_os_tres_sem_mudar_a_classe(self):  # o caso do PR 1146: antes, `classe: T · pareceres: review`
        self.commitar({"src/app.py": "v2\n"}, "entrega")
        saida = self.classe("develop")
        self.assertEqual((saida["classe"], saida["pareceres"]), ("T", TRES))
        self.assertEqual(saida["gatilhos_de_seguranca"], [CATRACA.GATILHO_DA_DEVELOP])

    def test_n_no_exigidos_do_pr_pede_os_tres(self):  # os herdeiros (entrega, publicar, proximo, H8) leem o exigidos_do_pr
        self.commitar({"src/app.py": "".join(f"v{i}\n" for i in range(30))}, "entrega")
        exigidos, gatilhos = fc.exigidos_do_pr(self.tmp, "p1", None, "refs/remotes/origin/develop")
        self.assertEqual((fc.classe_da_entrega(self.tmp, None, "develop")[0], exigidos), ("N", TRES))
        self.assertEqual(gatilhos, [CATRACA.GATILHO_DA_DEVELOP])

    def test_base_por_sha_fora_da_promocao_pede_os_tres(self):  # o Base-sha do brief não é base de promoção
        base = git("rev-parse", "develop", cwd=self.tmp)
        self.commitar({"docs/x.md": "# x\n"}, "doc")
        self.assertEqual(fc.exigidos_do_pr(self.tmp, "p1", None, base)[0], TRES)

    def test_promocao_segue_a_classe(self):  # a catraca não exige os três na promoção (BASES_DE_PROMOCAO)
        self.commitar({"src/app.py": "v2\n"}, "entrega")
        self.assertEqual(self.classe("main")["pareceres"], ["review"])
        self.assertEqual(fc.exigidos_do_pr(self.tmp, "p1", None, "origin/main")[0], ["review"])


class ProjetoSegueAClasse(Repo):
    def test_projeto_t_pede_so_o_review(self):  # fora do Forge, a catraca não roda no CI: a classe decide
        self.commitar({"src/app.py": "v2\n"}, "entrega")
        exigidos, gatilhos = fc.exigidos_do_pr(self.tmp, "p1", None, "develop")
        self.assertEqual((exigidos, gatilhos), (["review"], []))


if __name__ == "__main__":
    unittest.main()
