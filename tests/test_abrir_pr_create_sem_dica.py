"""bin/forge-abrir-pr (GH-DICA-EVENT-LISTEN, v049 E1.1125): o `gh pr create` que sai com 0 não passa à tela a dica do
`gh event listen` que ele escreve no stderr; a URL do stdout sai igual, e o erro do `gh` com rc diferente de 0 sai inteiro."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import CORPO, Repo  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

URL = "https://github.com/dono/repo/pull/9"
DICA = ("hint: if you need to wait for this pull request to be reviewed, merged, or closed before continuing, use this instead of polling:\n"
        "    gh event listen --resource https://github.com/dono/repo/pull/9 --event com.github.pull_request.state.changed.v1\n"
        "  - It prints the first event as a JSON line on stdout and exits; run it again to wait for the next one.\n"
        "  - Add `--timeout` to stop waiting after a while, for example `--timeout 30m`; it then exits with status 8.\n"
        "  - Events carry no details; read the pull request to see what changed.\n"
        "  - It misses changes made before it starts, so read the pull request once it is running.\n"
        "  - See `gh event listen --help` for other event types.\n"
        "  - Event subscriptions are in preview and may not be enabled for your account.\n")
ERRO = "GraphQL: Head sha can't be blank, Base sha can't be blank (createPullRequest)\nsegunda linha do erro\n"
# O dublê grava a chamada e o stdin, imprime a URL no stdout e o texto de GH_ERR no stderr, como o gh real.
GH_DUBLE = ("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$GH_LOG\"\ncat > \"$GH_CORPO\"\nprintf '%s\\n' \"$GH_URL\"\n"
            "printf '%s' \"$GH_ERR\" >&2\nexit \"${GH_RC:-0}\"\n")


class AbrirPRSemDica(Repo):
    def setUp(self):
        super().setUp()
        gh = Path(self.env["PATH"].split(":", 1)[0]) / "gh"
        gh.write_text(GH_DUBLE, encoding="utf-8")
        self.salvar("if x > 9:")

    def test_rc_0_traz_a_url_e_o_aviso_sem_a_dica_do_event_listen(self):  # ataque 1
        r = self.abrir(env={"GH_URL": URL, "GH_ERR": DICA})
        saida = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, saida)
        self.assertIn(URL + "\n", r.stdout)
        self.assertIn("forge-abrir-pr: x: PR em rascunho aberto para melhoria/x", r.stdout)
        self.assertNotIn("event listen", saida)
        self.assertNotIn("hint:", saida)

    def test_rc_1_traz_o_erro_do_gh_inteiro_e_o_codigo(self):  # ataque 2
        r = self.abrir(rc_gh="1", env={"GH_URL": "", "GH_ERR": ERRO})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(ERRO, r.stderr)
        self.assertIn("forge-abrir-pr: o gh pr create saiu com 1", r.stderr)
        self.assertNotIn("PR em rascunho aberto", r.stdout)

    def test_secao_faltando_sai_1_sem_chamar_o_gh(self):  # ataque 3
        r = self.abrir(corpo=(), env={"GH_URL": URL, "GH_ERR": DICA})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("faltam seções do modelo", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_corpo_vai_pelo_body_file_traco(self):  # ataque 4
        r = self.abrir(env={"GH_URL": URL, "GH_ERR": DICA})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x --body-file -"])
        self.assertEqual(self.corpo_gh.read_text(encoding="utf-8"), CORPO)


if __name__ == "__main__":
    unittest.main()
