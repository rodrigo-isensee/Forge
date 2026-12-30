"""bin/forge-abrir-pr (PR-RASCUNHO-NO-PRIMEIRO-COMMIT, v052 E900.1298): o --primeiro-commit abre o rascunho sem esperar os mutantes
nem a catraca, e o --revisao exige as duas, o brief, o remoto e o conflito antes de o PR dizer que está pronto para revisão."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from test_forge_abrir_pr import CORPO, RAIZ, BriefSelado  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)
from trocar_texto import trocar  # noqa: E402

COBRE = ("bin/forge-abrir-pr",)
AINDA_NAO = "Revisão: ainda não; o autor confere enquanto o CI testa\n\n"
CRIAR = "pr create --draft --base develop --head melhoria/x --title feat: x --body-file -"
VER = "pr view melhoria/x --json state --jq .state"
EDITAR = "pr edit melhoria/x --title feat: x --body-file -"
# O gh falso daqui responde também ao `pr view` com o GH_ESTADO e grava no log se recebeu o GITHUB_TOKEN.
GH_FALSO = ("#!/bin/sh\n[ -z \"$GITHUB_TOKEN\" ] || echo 'recebeu o GITHUB_TOKEN' >> \"$GH_LOG\"\nprintf '%s\\n' \"$*\" >> \"$GH_LOG\"\n"
            "if [ \"$2\" = view ]; then echo \"${GH_ESTADO-OPEN}\"; exit 0; fi\ncat > \"$GH_CORPO\"\nexit \"${GH_RC:-0}\"\n")


class PrimeiroCommit(BriefSelado):
    def setUp(self):
        super().setUp()
        self.falsos = self.dir.parent / "falsos"
        (self.falsos / "gh").write_text(GH_FALSO, encoding="utf-8")

    def head(self):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.dir, env=sem_manutencao(self.env), capture_output=True, text=True,
                              check=True).stdout.strip()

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
        self.assertEqual(self.chamadas_do_gh(), [VER, EDITAR])  # nem cria outro, nem tira do rascunho
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), f"Revisão: pronto no head {self.head()}\n\n{CORPO}")
        self.assertIn("PR pronto para revisão em melhoria/x", r.stdout)
        self.assertNotIn("faltam os mutantes", r.stdout)

    def test_revisao_recusa_o_head_que_mudou_durante_a_conferencia(self):
        """Sonda S4 do review: um commit de spec quebrada, enviado depois dos mutantes e antes do remoto, não sai como pronto."""
        self.salvar("if x > 9:")
        antes = self.head()
        spec = self.dir / "tests" / "mutantes" / "x.json"
        spec.write_text(trocar(spec.read_text(encoding="utf-8"), "if x > 9:", "if x > 8:"), encoding="utf-8")  # só na árvore, até o ls-remote
        real, feito = shutil.which("git"), self.falsos / "feito"
        (self.falsos / "git").write_text(
            f"#!/bin/sh\ncase \" $* \" in *' ls-remote '*) if [ ! -e '{feito}' ]; then : > '{feito}'\n"
            f"'{real}' -c user.name=t -c user.email=t@t commit -qam durante && '{real}' push -q origin melhoria/x; fi;; esac\n"
            f"exec '{real}' \"$@\"\n", encoding="utf-8")
        (self.falsos / "git").chmod(0o755)
        r = self.abrir("--revisao")
        self.assertNotEqual(self.head(), antes)  # o commit do meio aconteceu
        self.recusado(r, f"head: era {antes} no início da conferência e agora é {self.head()}")
        self.assertNotIn("remoto: ", r.stdout)  # e foi enviado: só o head guardado o acusa

    def test_revisao_so_edita_pr_aberto(self):
        self.salvar("if x > 9:")
        for estado in "MERGED", "CLOSED", "":
            with self.subTest(estado):
                self.log.unlink(missing_ok=True)
                r = self.abrir("--revisao", env={"GH_ESTADO": estado})
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"PR: melhoria/x não tem PR aberto (lido: {estado}): abra com --primeiro-commit", r.stdout)
                self.assertEqual(self.chamadas_do_gh(), [VER])

    def test_o_gh_nao_recebe_o_github_token(self):
        self.salvar("if x > 9:")
        for modo, chamadas in ("--primeiro-commit", [CRIAR]), ("--revisao", [VER, EDITAR]):
            with self.subTest(modo):
                self.log.unlink(missing_ok=True)
                r = self.abrir(modo, env={"GITHUB_TOKEN": "t"})
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(self.chamadas_do_gh(), chamadas)

    def test_revisao_com_o_gh_que_falha_na_edicao_sai_1(self):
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
