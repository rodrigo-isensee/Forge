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
        self.assertIn("passo que falhou: git init", r.stderr)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)  # erro de montagem não se passa por git antigo

    def test_commit_que_falha_e_erro_de_montagem_com_o_passo(self):
        r = self.preparar(NOVO.replace('for a in', '[ "$1" = -c ] && for a in "$@"; do [ "$a" = commit ] && exit 1; done\nfor a in', 1))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo que falhou: git commit", r.stderr)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)

    def test_mktemp_que_falha_e_erro_de_montagem(self):
        executavel(self.falsos / "mktemp", "#!/bin/bash\nexit 1\n")
        r = self.preparar(NOVO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo: mktemp", r.stderr)
        self.assertNotIn("passo que falhou", r.stderr)  # parou no mktemp, sem seguir montando em pasta vazia
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)

    def test_sem_controle_positivo_a_falha_nao_aprova(self):
        """Busca preguiçosa que não funciona nem sem a variável (S3): a falha com a variável não prova que o git a respeita."""
        r = self.preparar('#!/bin/bash\nfor a in "$@"; do [ "$a" = cat-file ] && exit 128; done\nexec /usr/bin/git "$@"\n')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("controlar a prova", r.stderr)
        self.assertNotIn("respeita GIT_NO_LAZY_FETCH", r.stdout)

    def test_config_global_do_usuario_nao_entra_na_prova(self):
        """S1/S3/S4: gpgsign, protocol.file.allow=never e hook global do usuário não mudam o resultado nem rodam."""
        hooks = self.home / "hooks"
        hooks.mkdir()
        executavel(hooks / "pre-commit", f"#!/bin/bash\necho rodou > {self.home}/hook.log\n")
        (self.home / ".gitconfig").write_text(
            "[commit]\n gpgsign = true\n[gpg]\n program = false\n[protocol \"file\"]\n allow = never\n[core]\n hooks" + "Path = " + str(hooks) + "\n")
        r = self.preparar(NOVO)
        self.assertIn("respeita GIT_NO_LAZY_FETCH", r.stdout, r.stdout + r.stderr)
        r = self.preparar(ANTIGO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ignora GIT_NO_LAZY_FETCH", r.stderr)
        self.assertFalse((self.home / "hook.log").exists(), "o hook da config do usuário rodou")

    def test_sem_git_o_passo_e_pulado(self):
        import os, shutil, subprocess
        bins = Path(self.tmp.name) / "bins"
        bins.mkdir()
        for f in ("dpkg-query", "sudo"):
            shutil.copy(self.falsos / f, bins / f)
        for f in ("awk", "grep", "sed", "cat", "env", "uname", "dirname", "basename", "mkdir", "rm", "mktemp", "tr", "head", "id", "date", "sort", "wc", "cut"):
            alvo = shutil.which(f, path="/usr/bin:/bin")
            if alvo:
                (bins / f).symlink_to(alvo)
        from test_ferramentas_portoes import SCRIPT
        r = subprocess.run(["/bin/bash", str(SCRIPT), "--simular"], env={"HOME": str(self.home), "PATH": str(bins), "TMPDIR": str(self.home)},
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertNotIn("passo que falhou", r.stderr, r.stderr)
        self.assertNotIn("respeita GIT_NO_LAZY_FETCH", r.stdout)
        self.assertNotIn("ignora GIT_NO_LAZY_FETCH", r.stderr)


if __name__ == "__main__":
    unittest.main()
