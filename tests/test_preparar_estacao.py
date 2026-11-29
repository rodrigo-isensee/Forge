"""GIT-SEM-LAZY-FETCH-ANTIGO (v048 E14.305): `preparar-estacao.sh` confere, pelo comportamento num clone parcial descartável, que o git
respeita GIT_NO_LAZY_FETCH, e recusa (rc 1, com o que atualizar) o git que a ignora. O git do teste é um invólucro do git real: o
"antigo" apaga a variável; o "novo" falha a leitura do blob ausente quando ela está ligada (o git da máquina pode ser de qualquer idade)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ferramentas_portoes import executavel, rodar  # noqa: E402

ANTIGO = "#!/bin/bash\nunset GIT_NO_LAZY_FETCH\nexec /usr/bin/git \"$@\"\n"
NOVO = """#!/bin/bash
for a in "$@"; do [ "$a" = cat-file ] && [ -n "${GIT_NO_LAZY_FETCH:-}" ] && exit 128; done
exec /usr/bin/git "$@"
"""


class GitSemLazyFetch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.falsos = Path(self.tmp.name) / "falsos"
        self.home.mkdir()
        self.falsos.mkdir()
        executavel(self.falsos / "dpkg-query", "#!/bin/bash\nprintf 'install ok installed'\n")  # pacotes do apt em dia
        executavel(self.falsos / "sudo", "#!/bin/bash\nexit 1\n")

    def preparar(self, git: str):
        executavel(self.falsos / "git", git)
        return rodar(self.home, self.falsos, "--simular")

    def test_git_que_ignora_a_variavel_e_recusado_com_o_que_atualizar(self):
        r = self.preparar(ANTIGO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ignora GIT_NO_LAZY_FETCH", r.stderr)
        self.assertIn("2.43.4", r.stderr)
        self.assertNotIn("GitHub CLI", r.stdout)  # parou antes dos passos seguintes

    def test_git_que_respeita_a_variavel_segue(self):
        r = self.preparar(NOVO)
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        self.assertIn("GitHub CLI", r.stdout)

    def test_a_conferencia_e_pelo_comportamento_nao_pela_versao(self):
        """Versão antiga declarada, mas que respeita (backport da distro), passa; versão nova que ignora, não."""
        r = self.preparar(NOVO.replace('exec /usr/bin/git "$@"', '[ "$1" = --version ] && { echo git version 2.39.2; exit 0; }\nexec /usr/bin/git "$@"'))
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        r = self.preparar(ANTIGO.replace('exec /usr/bin/git "$@"', '[ "$1" = --version ] && { echo git version 2.50.0; exit 0; }\nexec /usr/bin/git "$@"'))
        self.assertEqual(r.returncode, 1)

    def test_clone_parcial_que_nao_sai_nao_conta_como_respeito(self):
        """Falha ao montar o repositório de prova (git quebrado) não pode virar aprovação."""
        r = self.preparar("#!/bin/bash\n[ \"$1\" = --version ] && { echo git version 2.0; exit 0; }\nexit 1\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
