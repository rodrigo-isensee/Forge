"""bin/forge-abrir-pr (PR-RASCUNHO-NO-PRIMEIRO-COMMIT, v052 E900.1298): o --primeiro-commit abre o rascunho sem esperar os mutantes
nem a catraca, e o --revisao exige as duas, o brief, o remoto e o conflito antes de o PR dizer que está pronto para revisão."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import CORPO, RAIZ, BriefSelado  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-abrir-pr",)
AINDA_NAO = "Revisão: ainda não; o autor confere enquanto o CI testa\n\n"
CRIAR = "pr create --draft --base develop --head melhoria/x --title feat: x --body-file -"
EDITAR = "pr edit melhoria/x --title feat: x --body-file -"


class PrimeiroCommit(BriefSelado):
    def head(self):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def sujar(self):
        """Um primeiro commit com a spec de mutante desatualizada e a catraca `regras` vermelha (custo em bin/)."""
        self.salvar("if x > 7:")
        (self.dir / "bin").mkdir()
        (self.dir / "bin" / "x").write_text("#!/bin/sh\necho $ANTHROPIC_" + "API_KEY\n", encoding="utf-8")
        self.git("add", "bin")
        self.git("commit", "-qm", "custo")
        self.git("push", "-q", "origin", "melhoria/x")

    def recusado(self, r, *trechos):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for trecho in trechos:
            self.assertIn(trecho, r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_abre_o_rascunho_sem_esperar_mutantes_nem_catraca(self):
        self.sujar()
        r = self.abrir("--primeiro-commit")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [CRIAR])
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), AINDA_NAO + CORPO)
        self.assertIn("PR em rascunho aberto para melhoria/x", r.stdout)
        self.assertIn("faltam os mutantes e a catraca", r.stdout)

    def test_revisao_exige_mutantes_catraca_e_texto_do_pr(self):
        self.sujar()
        (self.dir / "corpo.md").write_text(CORPO.split("## Como medir")[0], encoding="utf-8")
        self.recusado(self.abrir("--revisao"), "mutante: ", "catraca regras: R-CUSTO", "catraca pr-texto: ")

    def test_os_dois_modos_exigem_o_brief_o_remoto_e_a_branch_sem_conflito(self):
        self.salvar("if x > 9:")
        self.git("switch", "-q", "develop")
        (self.dir / "lib.py").write_text("outra = 1\n", encoding="utf-8")
        self.git("add", "lib.py")
        self.git("commit", "-qm", "na base")
        self.git("push", "-q", "origin", "develop")
        self.git("switch", "-q", "melhoria/x")
        self.commitar(["fora.txt"])
        self.git("commit", "-q", "--allow-empty", "-m", "sem push")
        for modo in "--primeiro-commit", "--revisao":
            with self.subTest(modo):
                self.recusado(self.abrir(modo, "--brief", str(self.brief)), "brief: fora.txt fora da linha arquivos:",
                              "remoto: origin/melhoria/x", ": lib.py: traga a base")

    def test_revisao_verde_troca_o_corpo_do_pr_e_diz_o_head(self):
        self.salvar("if x > 9:")
        (self.dir / "corpo.md").write_text(AINDA_NAO + CORPO, encoding="utf-8")
        r = self.abrir("--revisao")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [EDITAR])  # nem cria outro, nem tira do rascunho
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), f"Revisão: pronto no head {self.head()}\n\n{CORPO}")
        self.assertIn("PR pronto para revisão em melhoria/x", r.stdout)
        self.assertNotIn("faltam os mutantes", r.stdout)

    def test_revisao_sem_pr_aberto_sai_1_com_o_comando(self):
        self.salvar("if x > 9:")
        r = self.abrir("--revisao", rc_gh="1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o gh pr edit saiu com 1", r.stderr)
        self.assertNotIn("pronto para revisão", r.stdout)

    def test_os_dois_modos_juntos_sao_erro_de_uso(self):
        self.salvar("if x > 9:")
        r = self.abrir("--primeiro-commit", "--revisao")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_o_fluxo_do_autor_manda_os_dois_tempos(self):
        for arquivo in "agents/tech-lead.md", "skills/briefs-e-conferencia/SKILL.md":
            texto = (RAIZ / arquivo).read_text(encoding="utf-8")
            self.assertIn("--primeiro-commit`", texto, arquivo)
            self.assertIn("`--revisao`", texto, arquivo)


if __name__ == "__main__":
    unittest.main()
